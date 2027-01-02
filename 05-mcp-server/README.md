# Stage 05: Wardrobe server

**Status:** built.

## What it does

Until now, only the scripts in this project could see the wardrobe. This stage lets other apps use it. You can open Claude Desktop, ask "What should I wear to work tomorrow?", and it looks through your real clothes and the real forecast.

It uses the Model Context Protocol (MCP), a shared standard for connecting AI apps to tools and data. Any app that supports MCP can connect, with no code written for that app.

## See it working first

```bash
uv run python 05-mcp-server/client.py
```

This shows what an app sees when it connects. It uses no AI and costs nothing. Add words, such as `navy hijab`, to search for something else.

Put `OUTFITIQ_DATA=data/test` in front to use the made-up wardrobe instead of the real one.

To click around instead, use the MCP Inspector, which needs [Node.js](https://nodejs.org/):

```bash
npx @modelcontextprotocol/inspector uv run python 05-mcp-server/server.py
```

## Connect it to Claude Desktop

1. Set your city in `.env`, as `OUTFITIQ_CITY=London`. No API key is needed for this stage, because Claude Desktop brings its own Claude.
2. Run `which uv` and `pwd` in this project's folder, and note both answers.
3. Open Claude Desktop's settings file, or create it if it isn't there. On a Mac it is `~/Library/Application Support/Claude/claude_desktop_config.json`. Add this, using your two answers. If the file already has other settings, keep them and add only the `mcpServers` part.

```json
{
  "mcpServers": {
    "outfit-iq": {
      "command": "/the/answer/from/which/uv",
      "args": [
        "run",
        "--directory",
        "/the/answer/from/pwd",
        "python",
        "05-mcp-server/server.py"
      ]
    }
  }
}
```

4. Quit Claude Desktop fully and open it again. The server is listed under the **+** button in the chat box, in **Connectors**.

If it isn't there, read `~/Library/Logs/Claude/mcp-server-outfit-iq.log`, which holds any error from the server.

If you use Claude Code, this does the same job:

```bash
claude mcp add outfit-iq -- uv run --directory "$(pwd)" python 05-mcp-server/server.py
```

## How it works

Claude Desktop starts `server.py` as a second program, and the two send messages through standard input and output. Nothing is opened to the internet.

A server can offer three kinds of thing. The difference is who decides to use them.

| Kind | Who decides | What this server offers |
|---|---|---|
| Tool | The model | `search_wardrobe`, `get_forecast`, `get_clothes_for_day` |
| Resource | The app or the person | `wardrobe://summary`, and `wardrobe://sections/hijabs` or any other section |
| Prompt | The person, from a menu | `dress_me`, which asks for one outfit |

## How it differs from stage 04

In stage 04, one program holds the chat, the loop and the tools. Here the server holds only the tools. The other app brings the chat, the model and the loop, and pays for the model.

The tools themselves are the ones from stage 04. `mcp_server.py` only describes them to other apps, so there is one version of the rules.

## Design choices

- **Home unless told otherwise:** the two weather tools take an optional city. Without one they use your city from `.env`. The answer names the place and country, so a wrong match shows.
- **Read only:** other apps can look at the wardrobe, but there is no tool to edit it or save a plan. An app you didn't write should get as little power as it needs.
- **Fresh data every time:** an app can leave the server running for days, so each call reads the wardrobe and the forecast again.
- **One step instead of two:** in stage 04 Claude must get the forecast before the clothes. Here `get_clothes_for_day` gets its own forecast, so another app can't call them in the wrong order.
- **Settings by hand:** the MCP library can write Claude Desktop's settings for you, but it starts the server outside this project, where the `outfitiq` code isn't installed. The settings above point at the project folder instead.

## What went wrong

The test client ignored `OUTFITIQ_DATA=data/test` and showed the real wardrobe. MCP starts the server without the settings from your terminal, so that secrets don't reach a program you may not have written. The client now passes on the `OUTFITIQ_` settings by name. Claude Desktop reads only your city from `.env`. It can't use `OUTFITIQ_DATA` from there, because that setting is read before `.env` is loaded.

The search, which came from stage 04, looked for letters anywhere in an item. "Red" found a tailored blazer, "navy hijab" found nothing, and "waterproof" found every coat, because it matched the name of an empty detail. Now each word has to match the start of a word, and an item has to match all of them.

The first question about another city skipped this server. Claude Desktop has its own weather tool, so it used that and repeated the last outfit. The descriptions now say to call `get_clothes_for_day` again for each new city. Asking this server for "Cornwall" would have given Cornwall in the United States, because the weather service only knows towns and cities. The description now says to use the main town.

## Limits

- **The other app chooses its tools:** descriptions can steer it towards these ones, but can't force it.
- **The outfit isn't checked:** the server controls which clothes it offers. The final choice is made in the other app, where this code can't check it.
- **One computer, one person:** the server runs on your own machine. Sharing it online would need sign-in, so that people see only their own clothes.
- **The other app sees your data:** the forecast includes your city, and the search returns your clothes. Connect only apps you trust.
