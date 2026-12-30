"""Dummy stack for the Atlantis PoC on factory (IDP-73 phase 2a). No cloud resources.

Same knobs as the local PoC stacks, to exercise the cases in GKE:
- note           -> update in place (the command's text changes)
- petLength      -> replace of RandomPet (the policy pack rejects more than 3)
- suffixLength   -> replace of RandomString
- extra=true     -> create of a new resource; back to false -> delete
- failOnApply    -> a command that fails only during `up`
- sleepOnApply   -> seconds an `up` command waits, to kill the Job mid-apply (G10)
"""
import pulumi
import pulumi_random as random
from pulumi_command import local

cfg = pulumi.Config()

pet = random.RandomPet("pet", prefix="factory", length=cfg.get_int("petLength") or 2)
suffix = random.RandomString(
    "suffix", length=cfg.get_int("suffixLength") or 6, special=False, upper=False
)

note = cfg.get("note") or "hello"
local.Command("note", create=f"echo note: {note}")

if cfg.get_bool("extra"):
    random.RandomId("extra", byte_length=4)

if cfg.get_bool("failOnApply"):
    local.Command("boom", create="echo forced failure >&2; exit 1")

sleep = cfg.get_int("sleepOnApply")
if sleep:
    local.Command("sleep", create=f"sleep {sleep}", triggers=[sleep])

token = cfg.require_secret("token")  # decrypted with the passphrase from the Job's Secret

pulumi.export("name", pulumi.Output.concat(pet.id, "-", suffix.result))
pulumi.export("tokenLength", token.apply(len))
