from langchain.agents import create_agent
from langchain_ollama import ChatOllama
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from src.tools.tools import web_search, scrape_url
from dotenv import load_dotenv

load_dotenv()

llm = ChatOllama(
    model="qwen2.5:1.5b",
    temperature=0
)

def build_search_agent():

    return create_agent(
        model=llm,
        tools=[web_search],
    )

def build_reader_agent():
    return create_agent(
        model=llm,
        tools=[scrape_url],
    )

# LCEL writer chain
writer_prompt = ChatPromptTemplate.from_messages(
    [
        ("system", "You are an expert research writer. Write a clear, structured, and insightful research reports."),
        ("human", """Write a detailed research report on the below topic.
        
        Topic: {topic}
        
        Research Gathered: {research}
        
        Structure the report as:
        - Introduction
        - Key Findings (minimum 3 well-explained points)
        - Conclusion
        - Sources (list all URLs found in the research)
        
        Be detailed, factual and professional."""),
    ]
)

writer_chain = writer_prompt | llm | StrOutputParser()

# critic chain
critic_prompt = ChatPromptTemplate.from_messages(
    [
        ("system", "You are an expert research critic. Critically analyze the research report and be honest and specific."),
        ("human", """Review the research report below and provide a detailed critique. Highlight any inaccuracies, missing information, or areas that could be improved. Be specific and provide constructive feedback.

        Research Report: {report}
        Respond in this exact format:
        Critique:
        - Point 1: [Your critique here]
        - Point 2: [Your critique here]
        - Point 3: [Your critique here]
       
        Areas for Improvement:
        - Suggest specific areas where the report could be improved or expanded upon.
        - Provide recommendations for additional research or sources that could enhance the report.
        
        Score: X/10 (where X is your score based on the quality of the report)

        Overall Assessment: [Your overall assessment here]
        """),
    ]
)

critic_chain = critic_prompt | llm | StrOutputParser()
