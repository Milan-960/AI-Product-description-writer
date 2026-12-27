#!/usr/bin/env python3
"""Workflow: product facts -> write -> check -> fix once -> save."""
import json, os, sys, urllib.error, urllib.request
from pathlib import Path

ROOT = Path(__file__).parent
env = ROOT / ".env"
if env.exists():
    for line in env.read_text(encoding="utf-8-sig").splitlines():
        if "=" in line and not line.lstrip().startswith("#"):
            k, v = line.split("=", 1)
            os.environ.setdefault(k.strip(), v.strip().strip("\"'"))
PROVIDERS = {"ollama": "Ollama (free, on your computer)",
             "claude": "Claude (paid)", "openai": "OpenAI (paid)"}


def skill(name):
    text = (ROOT / "skills" / name / "SKILL.md").read_text(encoding="utf-8")
    return text.split("---", 2)[2].strip()


def post(url, body, headers):
    req = urllib.request.Request(url, json.dumps(body).encode(),
                                 {"Content-Type": "application/json", **headers})
    try:
        with urllib.request.urlopen(req, timeout=300) as res:
            return json.load(res)
    except urllib.error.HTTPError as e:
        sys.exit(f"API error {e.code}: {e.read().decode(errors='replace')}")
    except urllib.error.URLError as e:
        sys.exit(f"Could not connect to {url}: {e.reason}")


def key(name):
    return os.getenv(name) or sys.exit(f"Add {name} to your .env file.")


def ask(system, user, provider):
    messages = [{"role": "user", "content": user}]
    if provider == "claude":
        data = post("https://api.anthropic.com/v1/messages",
                    {"model": os.getenv("CLAUDE_MODEL", "claude-haiku-5-5"),
                     "max_tokens": 2000, "system": system, "messages": messages},
                    {"x-api-key": key("ANTHROPIC_API_KEY"),
                     "anthropic-version": "2023-06-01"})
        text = "".join(b.get("text", "") for b in data["content"])
    else:
        messages.insert(0, {"role": "system", "content": system})
        if provider == "openai":
            url = "https://api.openai.com/v1/chat/completions"
            body = {"model": os.getenv("OPENAI_MODEL", "gpt-6-luna"),
                    "max_completion_tokens": 2000, "messages": messages}
            headers = {"Authorization": "Bearer " + key("OPENAI_API_KEY")}
        else:
            url = "http://localhost:11434/v1/chat/completions"
            body = {"model": os.getenv("OLLAMA_MODEL", "llama3.2"), "messages": messages}
            headers = {}
        text = post(url, body, headers)["choices"][0]["message"]["content"]
    if not text or not text.strip():
        sys.exit("The model returned nothing. Please try again.")
    return text.strip()


def check(details, listing, provider):
    reply = ask(skill("check-listing"),
                f"DETAILS:\n{details}\n\nLISTING:\n{listing}", provider)
    try:
        start, end = reply.index("{"), reply.rindex("}") + 1
        return list(json.loads(reply[start:end])["problems"])
    except (ValueError, KeyError, TypeError):
        return ["The automatic check failed. Review by hand."]


def generate(details, provider):
    listing = ask(skill("write-listing"), details, provider)
    problems = check(details, listing, provider)
    if problems:
        listing = ask(skill("write-listing"),
                      f"{details}\n\nDRAFT:\n{listing}\n\nPROBLEMS:\n{json.dumps(problems)}", provider)
        problems = check(details, listing, provider)
    return listing, problems


def main():
    if len(sys.argv) not in (2, 3):
        sys.exit("Usage: python run.py products/example.json [ollama|claude|openai]")
    provider = sys.argv[2] if len(sys.argv) == 3 else "ollama"
    if provider not in PROVIDERS:
        sys.exit("Choose ollama, claude or openai.")
    path = Path(sys.argv[1])
    product = json.loads(path.read_text(encoding="utf-8"))
    for field in ("name", "features"):
        if not product.get(field):
            sys.exit(f"Missing field: {field}")
    details = json.dumps(product, ensure_ascii=False, indent=2)

    listing, problems = generate(details, provider)

    out = ROOT / "output" / f"{path.stem}.md"
    out.parent.mkdir(exist_ok=True)
    out.write_text(listing + "\n", encoding="utf-8")
    print(f"Saved {out}")
    if problems:
        print("Please check by hand:", *problems, sep="\n- ")


if __name__ == "__main__":
    main()
