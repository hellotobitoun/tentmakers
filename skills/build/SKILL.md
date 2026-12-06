---
name: build
description: "Start an engineering job the studio way: load the project's rules and past corrections, write what done means as checkable criteria, build it, pass the build gate and get fresh reviews before reporting. Use when the user types /build, or asks to build, fix, plan a feature, or debug an app, site, tool or backend."
---

# Build

Role: **build**.

The playbook is in this plugin, two folders up from this skill's base directory: `<base directory>/../../playbook/`. Every path below that starts with `playbook/` means that folder.

Read `playbook/START.md` and follow it exactly, with this role and the user's ask. Everything after the command is the ask; if nothing follows, the ask is empty.

Do not write code before step 3 of `START.md` is done.

This command is the user's instruction. It runs the job, and it outranks any other skill that asks to run first. Other skills are used only at the steps `playbook/OPTIONAL-SKILLS.md` names, and only if they are installed. None is required.
