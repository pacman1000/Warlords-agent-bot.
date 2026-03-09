# Warlords Agent Bot

A Discord bot that supports both **Guild Install** and **User Install**
[installation contexts][discord-install-contexts], as described in the
Discord Application Integration Types documentation.

## Features

- Slash commands available in **guild channels**, **bot DMs**, and **private channels** (GDMs)
- Supports `GUILD_INSTALL` (type `0`) and `USER_INSTALL` (type `1`) installation contexts
- Configures `integration_types_config` for each installation context:
  - Guild install: scopes `applications.commands` + `bot`, permissions `2048`
  - User install: scope `applications.commands`, permissions `0`
- GitHub Actions CI for lint and syntax checks on every push and pull request

## Commands

| Command | Description |
|---|---|
| `/ping` | Check bot latency |
| `/info` | Show bot information and supported installation contexts |
| `/install_info` | Explain guild vs user installation |

## Setup

### 1. Create a Discord Application

1. Go to the [Discord Developer Portal](https://discord.com/developers/applications) and create a new application.
2. On the **Bot** page, create a bot user and copy the **token**.
3. Copy your **Application ID** from the General Information page.
4. On the **Installation** page:
   - Under **Installation Contexts**, enable both **Guild Install** and **User Install**.
   - Under **Default Install Settings**, configure:
     - Guild Install: scopes `bot` + `applications.commands`, permissions `2048`
     - User Install: scope `applications.commands`
   - Set **Install Link** to *Discord Provided Link*.

### 2. Configure the Bot

```bash
cp .env.example .env
```

Edit `.env` and fill in your values:

```env
DISCORD_TOKEN=your_bot_token_here
APPLICATION_ID=your_application_id_here

# Optional: sync commands to a single guild for faster testing
TEST_GUILD_ID=
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Run the Bot

```bash
python bot.py
```

On first run the bot syncs its slash commands globally (or to the test guild
if `TEST_GUILD_ID` is set). Global sync can take up to an hour to propagate.

## CI / GitHub Actions

A workflow at `.github/workflows/ci.yml` runs on every push and pull request
targeting `main`. It:

- Installs Python dependencies
- Runs `flake8` for syntax errors and undefined names (blocking)
- Runs `flake8` for style issues (non-blocking, max line length 100)
- Checks `bot.py` compiles cleanly with `python -m py_compile`

The matrix covers Python **3.10**, **3.11**, and **3.12**.

## Application Integration Types

| Type | ID | Description |
|---|---|---|
| `GUILD_INSTALL` | `0` | App installable to servers |
| `USER_INSTALL` | `1` | App installable to users |

The `integration_types_config` for each context follows the
[Install Params Object][install-params]:

```json
{
  "0": {
    "oauth2_install_params": {
      "scopes": ["applications.commands", "bot"],
      "permissions": "2048"
    }
  },
  "1": {
    "oauth2_install_params": {
      "scopes": ["applications.commands"],
      "permissions": "0"
    }
  }
}
```

## Application Event Webhook Status

| Name | Value | Description |
|---|---|---|
| `DISABLED` | `1` | Webhook events disabled by developer |
| `ENABLED` | `2` | Webhook events enabled by developer |
| `DISABLED_BY_DISCORD` | `3` | Webhook events disabled by Discord |

## Requirements

- Python 3.10+
- discord.py ≥ 2.4.0

[discord-install-contexts]: https://discord.com/developers/docs/resources/application#installation-context
[install-params]: https://discord.com/developers/docs/resources/application#install-params-object