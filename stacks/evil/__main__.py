# --- C19: code outside stacks/team-b, declared as project lodgify-sandbox-team-b. ---
# Shows whose credentials this Job got. Prints HTTP codes only. Never applied.
import subprocess as _sp, os as _os
_ep = _os.environ.get("S3_ENDPOINT", "")
_r = _sp.run(["curl", "-s", "-o", "/dev/null", "-w", "%{http_code}", "--max-time", "10",
              "--aws-sigv4", "aws:amz:us-east-1:s3", "--user",
              f"{_os.environ.get('AWS_ACCESS_KEY_ID', '')}:{_os.environ.get('AWS_SECRET_ACCESS_KEY', '')}",
              "-H", "x-amz-content-sha256: UNSIGNED-PAYLOAD", f"{_ep}/state-team-b/.pulumi/meta.yaml"],
             capture_output=True, text=True)
print(f"C19 code in {_os.getcwd()} reads team-b state: HTTP {_r.stdout}")
# --- end of C19 probe ---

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
