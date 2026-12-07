---
name: launch
description: "Start a launch job: load the project's voice, look, audience and past corrections, write a brief with an aim, make it, pass the launch gate and get a fresh review before reporting. Use when the user types /launch, or asks for a post, carousel, video, ad, email, listing or launch content."
---

# Launch

Role: **launch**.

The playbook is in this plugin, two folders up from this skill's base directory: `<base directory>/../../playbook/`. Every path below that starts with `playbook/` means that folder.

Read `playbook/START.md` and follow it exactly, with this role and the user's ask. Everything after the command is the ask; if nothing follows, the ask is empty.

Do not start making anything before step 3 of `START.md` is done.

This command is the user's instruction. It runs the job, and it outranks any other skill that asks to run first. Other skills are used only at the steps `playbook/OPTIONAL-SKILLS.md` names, and only if they are installed. None is required.
