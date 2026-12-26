<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/banners/hero-dark.svg">
  <img src="docs/assets/banners/hero-light.svg" width="100%" alt="Pulkit Saini. I build the software that businesses run on. Behind the name is a world map spreading out from Roorkee, India.">
</picture>

<table>
  <tr>
    <td align="center" width="415">
      <a href="https://gatiq.in"><img src="docs/assets/logos/gatiq.svg" height="60" alt="GatiQ Platforms LLP"></a>
      <br><br><b>Technical Director</b><br>GatiQ Platforms LLP
    </td>
    <td align="center" width="415">
      <a href="https://www.pydigitalsolution.me/"><picture><source media="(prefers-color-scheme: dark)" srcset="docs/assets/logos/py-digital-solution-dark.png"><img src="docs/assets/logos/py-digital-solution-light.png" height="60" alt="Py Digital Solution"></picture></a>
      <br><br><b>Co-founder and CTO</b><br>Py Digital Solution
    </td>
  </tr>
</table>

<div align="center">

My teams have delivered 100+ projects for 50+ clients, and we run four products of our own. I'm also pursuing an M.Tech in Artificial Intelligence at NIT Sikkim, class of 2028.

<a href="https://calendar.pyconnects.com/book/pulkit-saini-gatiq"><picture><source media="(prefers-color-scheme: dark)" srcset="docs/assets/icons/book-a-call-dark.svg"><img src="docs/assets/icons/book-a-call-light.svg" width="170" alt="Book a call"></picture></a>

[Products](#products) | [How I can help](#how-i-can-help) | [Open source](#open-source) | [Tech I work with](#tech-i-work-with) | [The journey](#the-journey) | [Recognition](#recognition) | [Connect](#connect)

</div>

## Products

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/animations/products-dark.svg">
  <img src="docs/assets/animations/products-light.svg" width="100%" alt="The logos of our four products. Py Connects: mail, chat, calendar and files. Q-Message: one shared WhatsApp inbox. Q-Reward: QR rewards for karigars. Py School: records, fees and attendance.">
</picture>

| Product | Who it helps | What it does |
|---|---|---|
| [**Py Connects**](https://pyconnects.com/) | Companies tired of separate logins | Puts business email, chat, calendar, files and documents in one account |
| [**Q-Message**](https://qmessage.vercel.app/) | Teams that sell and support on WhatsApp | Gives everyone one inbox, with chatbots, campaigns and an API |
| [**Q-Reward**](https://rewards.gatiq.in/) | Manufacturers who sell through karigars | Turns each QR scan into points that can be redeemed at a shop counter |
| [**Py School**](https://www.pyschoolsolutions.com/) | Indian schools | Handles admissions, attendance, fees, exams and parent accounts. Live in 6+ schools with 1,200+ students |

## How I can help

| If you need to | I can build |
|---|---|
| Replace spreadsheets and paper registers | An ERP or internal tool shaped around how you already work |
| Launch a software product | A SaaS platform, from first scope to a live, hosted product |
| Handle sales and support on WhatsApp | A shared inbox, chatbots and campaigns on your own number |
| Put AI to work in your business | Agents and automations connected to your own data and tools |
| Win more customers online | A fast website or online store that brings in enquiries |

You get a written scope before work starts, you see progress while it is being built, and you own the code.

[Book a call](https://calendar.pyconnects.com/book/pulkit-saini-gatiq) and tell me which one sounds like you.

## Open source

Three Python packages, published on PyPI and installable with `pip`.

| Package | What it does | Downloads, last month | Downloads, last 6 months |
|---|---|---:|---:|
| [**postman2openapi**](https://pypi.org/project/postman2openapi/) | Turns Postman collections into OpenAPI specs | 89 | 507 |
| [**geopointdb**](https://pypi.org/project/geopointdb/) | Finds city coordinates offline | 61 | 307 |
| [**pyforgeai**](https://pypi.org/project/pyforgeai/) | Builds AI agents | 33 | 120 |

<sub>From [PyPI Stats](https://pypistats.org/), December 2026, not counting mirror sites.</sub>

### pyforgeai: build AI agents

A small async framework for agents that remember, use tools and work with OpenAI, Anthropic, Gemini, Ollama, DeepSeek or Grok.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/diagrams/agent-dark.svg">
  <img src="docs/assets/diagrams/agent-light.svg" width="100%" alt="How a pyforgeai agent runs. Your input and memory become a prompt. The model answers, or calls a tool and is asked again with the result. The answer is saved to memory, and the engine repeats the cycle until the answer settles.">
</picture>

<details>
<summary><b>See the engine's exact rules, and a working example</b></summary>

<br>

```mermaid
flowchart TD
    A[Run the agent once] --> B{Did it fail?}
    B -- Yes --> C{Retries left?}
    C -- Yes --> D[Wait briefly] --> A
    C -- No --> E[Raise the error]
    B -- No --> F{Empty, repeated, or starts with 'final:'?}
    F -- Yes --> G[Return the answer]
    F -- No --> H{Step limit reached?}
    H -- Yes --> G
    H -- No --> I[Use the answer as the next input] --> A
```

Start [Ollama](https://ollama.com), pull `qwen3:4b`, and run `pip install "pyforgeai[ollama]"`. Then:

```python
import asyncio

from forgeai import Agent, Engine, ShortTermMemory, create_provider


async def main() -> None:
    agent = Agent(
        name="Helper",
        role="Python developer",
        goal="Answer Python questions clearly",
        tools=[],
        memory=ShortTermMemory(max_entries=10),
        provider=create_provider("ollama", model="qwen3:4b"),
    )
    print(await Engine(max_iterations=2).run(agent, "Explain asyncio in two sentences."))


asyncio.run(main())
```

</details>

[Read the pyforgeai docs](https://github.com/Pulkit-Py/pyforgeai)

### postman2openapi: turn a collection into a spec

Real output, shortened to fit. The example body becomes a typed schema.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/diagrams/postman2openapi-dark.svg">
  <img src="docs/assets/diagrams/postman2openapi-light.svg" width="100%" alt="A Postman request on the left and the OpenAPI it becomes on the right. The name becomes the summary, the method and path become an operation, and the example body becomes a schema with sku as a string and qty as an integer.">
</picture>

<details>
<summary><b>Convert your own collection</b></summary>

<br>

```bash
pip install postman2openapi
```

```python
from postman2openapi import (
    PostmanToOpenAPIConverter,
    read_postman_collection,
    write_openapi_spec,
)

collection = read_postman_collection("collection.json")
spec = PostmanToOpenAPIConverter().parse_postman_collection(collection)
write_openapi_spec(spec, "openapi.yaml")
```

</details>

[Read the postman2openapi docs](https://github.com/Pulkit-Py/postman2openapi)

### geopointdb: find any city offline

No API key and no internet connection. The map at the top of this page was drawn with it.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/animations/geopointdb-dark.svg">
  <img src="docs/assets/animations/geopointdb-light.svg" width="100%" alt="A Python session. Looking up Tokyo returns 35.6895, 139.69171. Searching for Roorkee returns India, latitude 29.86632, longitude 77.89118.">
</picture>

[Read the geopointdb docs](https://github.com/Pulkit-Py/geopointdb)

## Tech I work with

| Area | Tools |
|---|---|
| **Languages** | Python, TypeScript, JavaScript |
| **Backend** | FastAPI, Flask, NestJS, Node.js, Express |
| **Web and mobile** | React, Next.js, Astro, Tailwind CSS, React Native (Expo) |
| **Data** | PostgreSQL, MongoDB, Redis, Supabase, SQLite |
| **AI** | LangChain, RAG, LLM agents, OpenAI APIs, OpenCV |
| **Infrastructure** | Docker, Linux, Nginx, GitHub Actions, AWS, Azure, Google Cloud, Vercel |

## The journey

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/diagrams/journey-dark.svg">
  <img src="docs/assets/diagrams/journey-light.svg" width="100%" alt="A rising line from 2017 to 2026. 2017: first paid program, a chatbot. 2020: first client in digital marketing. 2023: work starts on Py School. 2024: Py Digital Solution is registered. 2026: our own products launch.">
</picture>

<details>
<summary><b>Earlier roles</b></summary>

<br>

| Company | Role | What I worked on |
|---|---|---|
| Codespire Solution | AI Full Stack Developer | LLM automation, medical report generation and proposal generation |
| Abhiwan Technology | AI/ML Developer | Chatbots, activity analytics and automated website testing |
| Kreative Minds | Python Developer | Backend modules, REST APIs and automation scripts |

</details>

## Recognition

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/animations/recognition-dark.svg">
  <img src="docs/assets/animations/recognition-light.svg" width="100%" alt="Certifications: Microsoft Certified Azure AI Fundamentals, December 2021. Microsoft Technology Associate, Security Fundamentals, March 2021. R Training from Spoken Tutorial, IIT Bombay, May 2022. Awards: first runner-up at Startup Conclave, Uttarakhand. First runner-up at Technomax 2022, RIT Roorkee. Presented 5 prototypes at Smart India Hackathon 2023.">
</picture>

## Connect

<div align="center">

Have a product to build, or a process stuck in spreadsheets? Pick a time and tell me about it.

<a href="https://calendar.pyconnects.com/book/pulkit-saini-gatiq"><picture><source media="(prefers-color-scheme: dark)" srcset="docs/assets/icons/book-a-call-dark.svg"><img src="docs/assets/icons/book-a-call-light.svg" width="170" alt="Book a call"></picture></a>

[LinkedIn](https://www.linkedin.com/in/pulkit-py/) | [X](https://x.com/pulkit_py) | [YouTube](https://www.youtube.com/pulkitpy) | [Instagram](https://www.instagram.com/pulkit_py/)

<sub>The artwork is generated by [a script in this repository](docs/build/build.py). City data from [GeoNames](https://www.geonames.org/), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).</sub>

</div>
