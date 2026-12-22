"""Second stack of the non-critical environment, for the multi-stack check.

Reads the `name` output of the base stack (lodgify-sandbox-non-critical) through a
StackReference, so a change to the base's name must be applied before this stack.
"""
import pulumi
from pulumi_command import local

cfg = pulumi.Config()
base = pulumi.StackReference(cfg.require("baseStack"))
base_name = base.require_output("name")

note = cfg.get("note") or "hello"
local.Command("consumer", create=pulumi.Output.concat("echo app ", note, " uses ", base_name))

pulumi.export("baseName", base_name)
