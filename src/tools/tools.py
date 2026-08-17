from langchain.tools import tool
import requests
from dotenv import load_dotenv
import os
from tavily import TavilyClient
from rich import print
from bs4 import BeautifulSoup
from readability import Document
import trafilatura
import re



load_dotenv()

tavily_client = TavilyClient(api_key=os.getenv("TAVLI_API_KEY"))    

@tool
def web_search(query: str) -> str:
    """
    Perform a web search using the Tavily API.

    Args:
        query (str): The search query.

    Returns:
        str: The search results.
    """
    try:
        response = tavily_client.search(query=query, max_results=5)
        print(response)
        out = []
        for r in response['results']:
            out.append(
                f"Title: {r['title']}\nURL: {r['url']}\nSnippet: {r['content'][:300]}\n"
            )
        return "\n------\n".join(out)
    except Exception as e:
        return f"An error occurred while performing the web search: {str(e)}"

@tool
def scrape_url(url: str) -> str:
    """
    Scrape and extract clean readable content from a given URL.
    Uses multiple extraction strategies for better reliability.

    Args:
        url (str): The URL to scrape.

    Returns:
        str: The scraped content.
    """

    headers = {
        "User-Agent":(
"Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) "
            "Chrome/124.0 Safari/537.36"
        ),
        "Accept-Language": "en-US,en;q=0.9",
        "Referrer": "https://www.google.com/",
    }

    try:
        response = requests.get(
            url,
            headers=headers,
            timeout=15,
        )

        response.raise_for_status()  # Raise an error for bad responses

        html = response.text
# stragegy: First try trafilatura, then readability, then BeautifulSoup
        extraction_methods = trafilatura.extract(
            html, 
            include_comments=False,
            include_tables=False
        )

        if extraction_methods and len(extraction_methods.strip()) > 200:
            cleaned = re.sub(r'\s+', ' ', extraction_methods)
            return cleaned[:5000]  # Return first 1000 characters for brevity
# Strategy 2: If trafilatura fails, use readability
        doc = Document(html)
        cleaned_html = doc.summary()

        soup = BeautifulSoup(cleaned_html, 'html.parser')

        for tag in soup([
            'script', 
            'style',
            'header',
            'footer',
            'nav',
            'aside',
            'form',
        ]):
            tag.decompose()

        text = soup.get_text(separator=' ', strip=True)

        cleaned_text = re.sub(r'\s+', ' ', text)

        if cleaned_text:
            return cleaned_text[:5000]  # Return first 1000 characters for brevity

        return "No readable content could be extracted from the URL."
        
    except requests.exceptions.Timeout:
        return "The request timed out while trying to scrape the URL."
    except requests.exceptions.HTTPError as http_err:
        return f"HTTP error occurred while scraping the URL: {http_err}"
    except Exception as e:
        return f"An error occurred while scraping the URL: {str(e)}"
