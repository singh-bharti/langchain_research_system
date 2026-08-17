from src.agents.agents import build_search_agent, build_reader_agent, writer_chain, critic_chain

def run_research_pipeline(topic: str) -> dict:
    state = {}

    print("\n" + " ="*50 )
    print("step 1 - search agent is working...")
    print("="*50)

    # Step 1: Use the search agent to gather information
    search_agent = build_search_agent()
    search_results = search_agent.invoke({
        "messages": [
            ("user", f"Find recent, reliable and detailed information on the topic: {topic}")
        ]
    })

    state['search_results'] = search_results['messages'][-1].content

    print("\n search result ", state['search_results'])


    # Step 2: Use the reader agent to scrape content from the search results
    print("\n" + " ="*50 )
    print("step 2 - Reader agent is scraping top resources...")
    print("="*50)

    reader_agent = build_reader_agent()
    reader_result = reader_agent.invoke({
        "messages": [
            ("user",
            f"Based on the following search result about '{topic}', "
            f"pick the most relevant URLs and scrape it for deeper content.\n\n"
            f"Search Result:\n{state['search_results'][:800]}" # Limit to first 800 characters for brevity
        )]
    })

    state['scraped_content'] = reader_result['messages'][-1].content

    print("\n scraped content: \n", state['scraped_content'])

    # Step 3: Compile the research gathered
    print("\n"+" ="*50)
    print("step 3 - Writer is drafting the report ...")
    print("="*50)
    
    research_gathered =  (
        f"Search Results:\n{state['search_results']}\n\n"
        f"Scraped Content:\n{state['scraped_content']}"
    )

    state['report'] = writer_chain.invoke({
        "topic" : topic,
        "research" : research_gathered
    })

    print("\n Final Report\n", state['report'])

    # Step 4: Generate a research report using the writer chain (critic chain)
    print("\n"+" ="*50)
    print("step 4 - critic is reviewing the report ")
    print("="*50)

    state['feedback'] = critic_chain.invoke({
        "report":state['report']
    })

    print("\n critic report \n", state['feedback'])
    
    return state

