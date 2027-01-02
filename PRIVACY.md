<!-- Built from privacy.toml. Change that file, then run ANTfrastructure's privacy_facts.py --write. -->

# Privacy policy for OrchestrANT

For the installed program and the Python package. Last changed: 2 January 2027. [Deutsch](PRIVACY.de.md)

**In short:** OrchestrANT works on your own device. It has no account and no advertising, and it sends nothing to me. It connects to
GitHub when you download a language model, and to a server when you name one. One Microsoft component on Windows can
[report to Microsoft](#connections-to-other-companies).

Responsible: Jonas Heinle, [contact@jonasheinle.de](mailto:contact@jonasheinle.de)

## What it works with

| Data | What happens with it |
| --- | --- |
| Camera pictures and photos | It looks for people, animals and things in them, on your device. It does not save them. |
| What it found | Kept in memory, so that the assistant can answer questions about it. Gone when you close the program. |
| Chats with a model on your device | They stay on your device and are not saved. |
| Chats with a server | If you enter a server's address, your messages and the conversation before them go to that server. Its operator decides what happens to them. The program does not save your API key. |
| Your own documents | If you index a folder from the command line, the text of its documents goes into an index file on your device, at the place you name. |
| The monitor in a browser (`--web`) | Only your own device can open it, unless you choose another address with `--host`. Then everyone on that network can see the picture. There is no password, and the connection is not encrypted. |
| Settings and language models | On Windows in `%LOCALAPPDATA%\OrchestrANT`, on Linux in `~/.local/share/orchestrant`. |
| A log | What the program did, and its errors. On Windows in `%LOCALAPPDATA%\OrchestrANT\logs`, on Linux in `~/.local/state/orchestrant/logs`. It is never sent. |

## Connections to other companies

### GitHub

- When: You download a language model. The assistant's page also asks for the models' sizes.
- It receives: Your IP address and what was requested
- [Its privacy policy](https://docs.github.com/privacy)

### Microsoft

- When: On Windows, detection on the graphics card uses Microsoft's DirectML. Microsoft built a usage report into it.
- It receives: Technical data about its use, such as the graphics card and errors. Microsoft's licence says that you can turn off much of it, but not all. The Windows settings are under *Settings → Privacy & security → Diagnostics & feedback*. I do not receive it.
- [Its privacy policy](https://aka.ms/privacy)

Each company handles this data under its own privacy policy.

## Deleting your data

Uninstalling leaves the folders named above. Delete them, and any index file you made.

## Your rights

I receive no data from it, so I have none that I could show, correct or delete. If you write to me,
I use your message only to answer you. For questions, or if you think something here is wrong,
write to the address above. You can also complain to a data protection authority.

## Changes

A new version of this page replaces this one. Its
[history](https://github.com/Kataglyphis/OrchestrANT/commits/develop/PRIVACY.md) shows every change.
