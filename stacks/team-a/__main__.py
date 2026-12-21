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

# C12: deliberate failure, the preview must be reported as failed.
raise RuntimeError("C12: deliberate preview failure")
