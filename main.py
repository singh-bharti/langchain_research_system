# from src.tools.tools import web_search, scrape_url
from src.pipelines.pipelines import run_research_pipeline


# output = web_search.invoke("what is the current status of USA-IRAN war?")
# output = scrape_url.invoke("https://www.theguardian.com/world/us-israel-war-on-iran")
run_research_pipeline("All the prime ministers of India with there contribution and crtics about them")