# Sources and Design Rationale

The sources below were reviewed on 2026-11-18. The template was simplified on 2026-11-21 to match the user's preferences. The notes summarize design choices. The template keeps its own rules and tool requirements.

## Official Sources

| Source | What we used |
| --- | --- |
| [OpenAI: AGENTS.md](https://learn.chatgpt.com/docs/agent-configuration/agents-md) | Repository rules and differences in discovery for directory, global, and override instructions |
| [OpenAI: Harness engineering](https://openai.com/index/harness-engineering/) | Keep project knowledge easy to find in the repository and keep the entry point short |
| [GitHub: Repository custom instructions](https://docs.github.com/en/copilot/how-tos/copilot-on-github/customize-copilot/add-custom-instructions/add-repository-instructions) and [support matrix](https://docs.github.com/en/copilot/reference/custom-instructions-support) | Provide a Copilot entry point and distinguish support by client and feature |
| [VS Code: Custom instructions reference](https://code.visualstudio.com/docs/agents/reference/custom-instructions-reference) | Check which instructions were actually loaded and which files were read |
| [Anthropic: Claude Code best practices](https://code.claude.com/docs/en/best-practices) | Keep standing instructions short, provide ways to verify work, and distinguish guidance from hard requirements |

Client behavior can change. Clients discover project rules independently of the model name. Read relevant docs and local rules when needed, and check which rules are in effect.

## Open-Source and Third-Party Practices

| Source | What we used and how |
| --- | --- |
| [sammcj/agentic-coding](https://github.com/sammcj/agentic-coding) | Tool-neutral rules, small steps, and a handoff. Plugin, model, and multi-agent choices remain project-specific |
| [github/spec-kit](https://github.com/github/spec-kit) | Connect requirements, plans, tasks, and verification. Choose only the tools the project needs |
| [coleam00/context-engineering-intro](https://github.com/coleam00/context-engineering-intro) | Separate requirements, examples, references, and verification context. Choose size and measures per project |
| [Simon Willison: First run the tests](https://simonwillison.net/guides/agentic-engineering-patterns/first-run-the-tests/) | Establish a relevant test baseline and adjust the check scope to the risk |
| [HumanLayer: Writing a good CLAUDE.md](https://www.humanlayer.dev/blog/writing-a-good-claude-md) | Keep standing rules short, read details as needed, and choose the rule count based on the project |

## Template Choices

- The AI fills in and updates relevant project docs. The user provides requirements and approval in conversation.
- The root rules are the source of truth. The full generated Copilot copy reduces reliance on clients following cross-file links. The AI syncs it after editing the rules. CI checks consistency.
- Workflow functions, no nested functions, an explicit Python `main()`, and a file layout based on complexity reflect the user's choices about code organization.
- Use classes and abstract classes where useful. Choose the framework, model ID, coverage, and file length based on the project.
- Keep project requirements, actual commands, design decisions, and task records in separate places. Put workflow guidance in the prompt guide and design decisions in the architecture doc to reduce duplicate files.
- High-impact actions require explicit approval. Reuse approval already granted for the same scope. The rules work alongside sandboxes, client permissions, secret management, and CI.

## CI Sources and License

The workflow uses read-only permissions and pins the upstream commits already checked.

- [actions/checkout v7.0.1](https://github.com/actions/checkout/releases/tag/v7.0.1) at `3d3c42e5aac5ba805825da76410c181273ba90b1`.
- [actions/setup-python v7.1.0](https://github.com/actions/setup-python/releases/tag/v7.1.0) at `6d4fd22b20465ccc0f7354476588e8df7c9ca0e0`.

This template uses the [MIT license](../LICENSE). Follow the original license when reusing third-party code. Choose an appropriate license for new project content and keep notices for reused material.
