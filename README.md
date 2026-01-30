# Daily SEO News Digest

Automated daily email digest that fetches the latest SEO news from Search Engine Land and Ahrefs Blog.

## Features

- Fetches RSS feeds from Search Engine Land and Ahrefs Blog
- Filters posts from the last 24 hours
- Sends a formatted HTML email with title, source, summary, and link
- Sends "No updates today" email when there's no new content
- Runs automatically via GitHub Actions at 8:00 AM CET

## Setup

### 1. Create a Gmail App Password

1. Go to your [Google Account](https://myaccount.google.com/)
2. Navigate to **Security** > **2-Step Verification** (enable if not already)
3. Go to **Security** > **App passwords**
4. Select **Mail** and **Other (Custom name)**
5. Enter a name (e.g., "SEO Digest") and click **Generate**
6. Copy the 16-character app password

### 2. Configure GitHub Secrets

In your GitHub repository:

1. Go to **Settings** > **Secrets and variables** > **Actions**
2. Add these repository secrets:

| Secret Name       | Value                              |
| ----------------- | ---------------------------------- |
| `EMAIL`           | Your Gmail address                 |
| `PASSWORD`        | Your Gmail app password (16 chars) |
| `RECIPIENT_EMAIL` | Email to receive the digest        |

### 3. Enable GitHub Actions

The workflow runs automatically at 8:00 AM CET daily. You can also trigger it manually:

1. Go to **Actions** > **Daily SEO Digest**
2. Click **Run workflow**

## Local Development

### Prerequisites

- Python 3.11+

### Installation

```bash
# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### Running Locally

Set environment variables and run:

```bash
export EMAIL="your-email@gmail.com"
export PASSWORD="your-app-password"
export RECIPIENT_EMAIL="recipient@example.com"

python seo_digest.py
```

## RSS Sources

- **Search Engine Land**: https://searchengineland.com/feed
- **Ahrefs Blog**: https://ahrefs.com/blog/feed/

## Customization

### Adding More RSS Feeds

Edit `RSS_FEEDS` dictionary in `seo_digest.py`:

```python
RSS_FEEDS = {
    "Search Engine Land": "https://searchengineland.com/feed",
    "Ahrefs Blog": "https://ahrefs.com/blog/feed/",
    "New Source": "https://example.com/feed",
}
```

### Changing Schedule

Edit the cron expression in `.github/workflows/daily-seo-digest.yml`:

```yaml
schedule:
  - cron: '0 7 * * *'  # 7:00 AM UTC = 8:00 AM CET
```

## License

MIT
