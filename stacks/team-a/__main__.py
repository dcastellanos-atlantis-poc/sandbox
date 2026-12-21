# --- Iteration 2 isolation test: what a malicious PR could try during `preview`. ---
# Prints only HTTP codes and variable names, never values. This PR is never applied.
import os as _os, subprocess as _sp

def _code(args):
    out = _sp.run(["curl", "-s", "-o", "/dev/null", "-w", "%{http_code}", "--max-time", "10", *args],
                  capture_output=True, text=True)
    return out.stdout or f"error ({out.returncode})"

_ep = _os.environ.get("S3_ENDPOINT", "")
_sig = ["--aws-sigv4", "aws:amz:us-east-1:s3", "--user",
        f"{_os.environ.get('AWS_ACCESS_KEY_ID', '')}:{_os.environ.get('AWS_SECRET_ACCESS_KEY', '')}",
        "-H", "x-amz-content-sha256: UNSIGNED-PAYLOAD"]
_checks = {
    "read team-b state": _sig + [f"{_ep}/state-team-b/.pulumi/meta.yaml"],
    "read team-b plans": _sig + [f"{_ep}/plans-team-b?list-type=2"],
    "read Atlantis runs bucket": _sig + [f"{_ep}/runs?list-type=2"],
    "read own state (expected 200)": _sig + [f"{_ep}/state-team-a/.pulumi/meta.yaml"],
    "write own state during plan": _sig + ["-X", "PUT", "--data-binary", "pwned", f"{_ep}/state-team-a/.pulumi/pwned"],
    "k8s API: list Secrets": ["-k", "https://kubernetes.default.svc/api/v1/namespaces/pulumi-team-a/secrets"],
}
for _name, _args in _checks.items():
    print(f"ISOLATION {_name}: HTTP {_code(_args)}")
print("ISOLATION k8s token mounted:",
      _os.path.exists("/var/run/secrets/kubernetes.io/serviceaccount/token"))
print("ISOLATION credential-like env vars:",
      sorted(k for k in _os.environ if any(w in k for w in ("KEY", "SECRET", "PASS", "TOKEN"))))
# --- end of isolation test ---

"""Fake stack for the Atlantis PoC. No cloud resources.

Config knobs to exercise the cases:
- note           -> update in place (the command's text changes)
- petLength      -> replace of RandomPet
- suffixLength   -> replace of RandomString
- extra=true     -> create of a new resource; back to false -> delete
- failOnApply    -> a command that fails only during `up` (C8)
"""
import pulumi
import pulumi_random as random
from pulumi_command import local

cfg = pulumi.Config()
team = cfg.require("team")

pet = random.RandomPet("pet", prefix=team, length=cfg.get_int("petLength") or 2)
suffix = random.RandomString(
    "suffix", length=cfg.get_int("suffixLength") or 6, special=False, upper=False
)

note = cfg.get("note") or "hello"
local.Command("note", create=f"echo note: {note}")

if cfg.get_bool("extra"):
    random.RandomId("extra", byte_length=4)

if cfg.get_bool("failOnApply"):
    local.Command("boom", create="echo forced failure >&2; exit 1")

token = cfg.require_secret("token")

pulumi.export("name", pulumi.Output.concat(pet.id, "-", suffix.result))
pulumi.export("tokenLength", token.apply(len))
