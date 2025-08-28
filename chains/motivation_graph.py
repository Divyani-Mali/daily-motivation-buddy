import os
from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain.prompts import PromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langgraph.graph import StateGraph, END
from typing import TypedDict


load_dotenv()


# Define the shared state
class MotivationState(TypedDict):
    
    mood : str
    goal : str
    quote : str
    plan : str
    tip : str

def build_motivation_graph():

    llm = ChatGoogleGenerativeAI(
        model="gemini-1.5-flash",
        google_api_key=os.getenv("GOOGLE_API_KEY"),
        temperature=0
    )
    parser = StrOutputParser()


    # Define prompts 
    quote_prompt = PromptTemplate(
        input_variables=["mood"],
        template="The user feels {mood}. Give one short motivational quote to uplift them."
    )

    plan_prompt = PromptTemplate(
        input_variables=["quote","goal"],
        template="Given this quote: {quote}, and the user's goal: {goal}, suggest a short plan for the day in 3 bullet points."
    )

    tips_prompt = PromptTemplate(
        input_variables=["plan"],
        template = "Based on this plan: {plan}, suggest one practical life tip to stay consistent."
    )

    # define node function
    def generate_quote(state: MotivationState):
        quote = (quote_prompt | llm | parser).invoke({"mood": state["mood"]})
        return {"quote": quote.strip()}
    
    def generate_plan(state: MotivationState):
        plan = (plan_prompt | llm | parser).invoke({
            "quote": state["quote"],
            "goal": state["goal"]
        })
        return {"plan":plan.strip()}
    
    def generate_tip(state: MotivationState):
        tip = (tips_prompt | llm | parser).invoke({"plan": state["plan"]})
        return {"tip": tip.strip()}
    

    # Build LangGraph

    workflow = StateGraph(MotivationState)

    workflow.add_node("quote", generate_quote)
    workflow.add_node("plan", generate_plan)
    workflow.add_node("tip", generate_tip)

    workflow.set_entry_point("quote")
    workflow.add_edge("quote","plan")
    workflow.add_edge("plan","tip")
    workflow.add_edge("tip", END)

    return workflow.compile()