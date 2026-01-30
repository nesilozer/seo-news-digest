#!/usr/bin/env python3
"""
Daily SEO News Digest Automation
Fetches RSS feeds from SEO blogs and sends a daily email digest.
"""

import os
import smtplib
import feedparser
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from datetime import datetime, timedelta, timezone
from typing import Optional
import html
import re


RSS_FEEDS = {
    "Search Engine Land": "https://searchengineland.com/feed",
    "Ahrefs Blog": "https://ahrefs.com/blog/feed/",
}


def get_entry_date(entry: dict) -> Optional[datetime]:
    """Extract and parse the publication date from an RSS entry."""
    date_fields = ["published_parsed", "updated_parsed"]

    for field in date_fields:
        if field in entry and entry[field]:
            try:
                return datetime(*entry[field][:6], tzinfo=timezone.utc)
            except (TypeError, ValueError):
                continue
    return None


def clean_html(text: str) -> str:
    """Remove HTML tags and decode entities."""
    text = re.sub(r"<[^>]+>", "", text)
    text = html.unescape(text)
    text = " ".join(text.split())
    return text


def extract_summary(entry: dict, max_length: int = 200) -> str:
    """Extract a one-sentence summary from the entry."""
    content = ""

    if "summary" in entry:
        content = entry.summary
    elif "description" in entry:
        content = entry.description
    elif "content" in entry and entry.content:
        content = entry.content[0].get("value", "")

    content = clean_html(content)

    if not content:
        return "No summary available."

    # Get first sentence
    sentence_end = re.search(r"[.!?](?:\s|$)", content)
    if sentence_end and sentence_end.end() <= max_length:
        return content[: sentence_end.end()].strip()

    # Truncate if too long
    if len(content) > max_length:
        return content[: max_length - 3].rsplit(" ", 1)[0] + "..."

    return content


def fetch_recent_posts(hours: int = 24) -> list[dict]:
    """Fetch posts from all RSS feeds published within the specified hours."""
    cutoff_time = datetime.now(timezone.utc) - timedelta(hours=hours)
    recent_posts = []

    for source_name, feed_url in RSS_FEEDS.items():
        try:
            feed = feedparser.parse(feed_url)

            if feed.bozo and not feed.entries:
                print(f"Warning: Error parsing {source_name} feed")
                continue

            for entry in feed.entries:
                pub_date = get_entry_date(entry)

                if pub_date and pub_date > cutoff_time:
                    recent_posts.append({
                        "title": entry.get("title", "Untitled"),
                        "link": entry.get("link", ""),
                        "source": source_name,
                        "published": pub_date,
                        "summary": extract_summary(entry),
                    })
        except Exception as e:
            print(f"Error fetching {source_name}: {e}")

    # Sort by publication date (newest first)
    recent_posts.sort(key=lambda x: x["published"], reverse=True)
    return recent_posts


def format_email_html(posts: list[dict]) -> str:
    """Format posts into an HTML email body."""
    if not posts:
        return """
        <html>
        <body style="font-family: Arial, sans-serif; max-width: 600px; margin: 0 auto;">
            <h2 style="color: #333;">Daily SEO News Digest</h2>
            <p style="color: #666;">No updates today. Check back tomorrow!</p>
        </body>
        </html>
        """

    html_content = """
    <html>
    <body style="font-family: Arial, sans-serif; max-width: 600px; margin: 0 auto;">
        <h2 style="color: #333;">Daily SEO News Digest</h2>
        <p style="color: #666;">Here are today's SEO news updates:</p>
    """

    for post in posts:
        pub_date = post["published"].strftime("%B %d, %Y at %H:%M UTC")
        html_content += f"""
        <div style="margin-bottom: 20px; padding: 15px; border-left: 3px solid #4285f4; background: #f8f9fa;">
            <h3 style="margin: 0 0 8px 0;">
                <a href="{html.escape(post['link'])}" style="color: #1a0dab; text-decoration: none;">
                    {html.escape(post['title'])}
                </a>
            </h3>
            <p style="margin: 0 0 8px 0; color: #666; font-size: 12px;">
                <strong>{html.escape(post['source'])}</strong> • {pub_date}
            </p>
            <p style="margin: 0; color: #333; font-size: 14px;">
                {html.escape(post['summary'])}
            </p>
        </div>
        """

    html_content += """
        <hr style="border: none; border-top: 1px solid #eee; margin: 20px 0;">
        <p style="color: #999; font-size: 12px;">
            This digest was automatically generated. Sources: Search Engine Land, Ahrefs Blog.
        </p>
    </body>
    </html>
    """

    return html_content


def format_email_text(posts: list[dict]) -> str:
    """Format posts into a plain text email body."""
    if not posts:
        return "Daily SEO News Digest\n\nNo updates today. Check back tomorrow!"

    text_content = "Daily SEO News Digest\n" + "=" * 40 + "\n\n"

    for post in posts:
        pub_date = post["published"].strftime("%B %d, %Y at %H:%M UTC")
        text_content += f"📰 {post['title']}\n"
        text_content += f"   Source: {post['source']} • {pub_date}\n"
        text_content += f"   Summary: {post['summary']}\n"
        text_content += f"   Link: {post['link']}\n\n"

    text_content += "-" * 40 + "\n"
    text_content += "Sources: Search Engine Land, Ahrefs Blog\n"

    return text_content


def send_email(subject: str, html_body: str, text_body: str) -> bool:
    """Send an email using Gmail SMTP."""
    email_address = os.environ.get("EMAIL")
    email_password = os.environ.get("PASSWORD")
    recipient = os.environ.get("RECIPIENT_EMAIL")

    if not all([email_address, email_password, recipient]):
        print("Error: Missing required environment variables (EMAIL, PASSWORD, RECIPIENT_EMAIL)")
        return False

    msg = MIMEMultipart("alternative")
    msg["Subject"] = subject
    msg["From"] = email_address
    msg["To"] = recipient

    msg.attach(MIMEText(text_body, "plain"))
    msg.attach(MIMEText(html_body, "html"))

    try:
        with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
            server.login(email_address, email_password)
            server.sendmail(email_address, recipient, msg.as_string())
        print(f"Email sent successfully to {recipient}")
        return True
    except smtplib.SMTPAuthenticationError:
        print("Error: Authentication failed. Check your email and app password.")
        return False
    except Exception as e:
        print(f"Error sending email: {e}")
        return False


def main():
    """Main function to run the SEO digest automation."""
    print("Fetching SEO news from RSS feeds...")
    posts = fetch_recent_posts(hours=24)

    print(f"Found {len(posts)} new posts from the last 24 hours")

    today = datetime.now().strftime("%B %d, %Y")

    if posts:
        subject = f"SEO News Digest - {today} ({len(posts)} articles)"
    else:
        subject = f"SEO News Digest - {today} (No updates)"

    html_body = format_email_html(posts)
    text_body = format_email_text(posts)

    success = send_email(subject, html_body, text_body)

    if success:
        print("Daily SEO digest sent successfully!")
    else:
        print("Failed to send daily SEO digest")
        exit(1)


if __name__ == "__main__":
    main()
