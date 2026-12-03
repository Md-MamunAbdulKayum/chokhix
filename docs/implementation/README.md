# Implementation diagrams

Visual guides to how Chokhix is built and how a request flows through it. The
diagrams use [Mermaid](https://mermaid.js.org/), which renders directly in
GitHub, Cursor, and most Markdown viewers.

Read them in this order:

| # | Diagram | What it answers |
| - | ------- | --------------- |
| 1 | [Component architecture](component-architecture.md) | What are the pieces and how are they wired? |
| 2 | [Request sequence](request-sequence.md) | What happens, step by step, for one request? |
| 3 | [Auth provider flow](auth-provider-flow.md) | How does a provider decide, and how does that become a response? |
| 4 | [Class diagram](class-diagram.md) | What are the classes and their relationships? |
| 5 | [Data model](data-model.md) | What is recorded for each request (and where it is going)? |

All diagrams describe the backend in `services/api`. They are kept close to the
code; when you change a module, update the matching diagram.
