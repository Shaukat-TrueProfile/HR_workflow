from langgraph.graph import StateGraph , START, END
from groq import Groq
from typing import TypedDict
from src.prompts_for_workflow import resume_parsing_prompt
from dotenv import load_dotenv
from langchain_groq import ChatGroq
from langchain_core.messages import SystemMessage, HumanMessage
from langchain_core.prompts import ChatPromptTemplate
from langchain.output_parsers import PydanticOutputParser
from pydantic import BaseModel ,RootModel
from typing import TypedDict, Any,Dict, Optional, List
import json
import os
from pydantic import ValidationError

import logging
# logger = logging.getLogger()
# load_dotenv()
###################### new #####################################
class JD_Parsed(RootModel[Dict[str, Any]]):   # use root mode so you do not need to do "JD": { "JD": { "Job Title": "Data Scientist" } }
    pass
class cv_Parsed(RootModel[Dict[str, Any]]):   # use root mode so you do not need to do "JD": { "JD": { "Job Title": "Data Scientist" } }
    pass

class Scores(BaseModel):
    Job_Title: int
    Work_Mode: int
    profile: int
    Location: int
    Job_Level: int
    Experience_Required : int
    Key_Responsibilities: int
    Required_Education: int
    Required_Certifications: int
    Required_Core_Skills: int
    Required_Soft_Skills: int
    Required_Technical_Skills: int
    Required_Frameworks_Libraries_and_Softwear: int
    Required_Languages: int
    Department: int
    Job_Keywords: int

# --- State type ---
class Evaluation_State(TypedDict):
    JD_text: str
    JD_parsed: dict
    JD_prsing_prompt: str

    Resume_text : List[str]
    Resume_parsed : dict
    resume_parsing_prompt : str

    scores: List[Dict[str, Optional[Scores]]]
    Evaluation_prompt: str
############################################                     cv parsing workflow                     ############################################

def Resume_parsing_node(state: Evaluation_State):
    resumes = state["Resume_text"]
    parsed_results = []

    parser = PydanticOutputParser(pydantic_object=cv_Parsed)
    prompt = state["resume_parsing_prompt"]

    for resume in resumes:
        # Define prompt dynamically for each resume
        prompt_template = ChatPromptTemplate.from_messages([
            SystemMessage(content=f"{prompt}\n"),
            HumanMessage(content=(
                f"This is Resume object:\n{resume}\n\n"
                f"{parser.get_format_instructions()}"
            ))
        ])

        # Try multiple fallback models
        model_candidates = [
            "gemma2-9b-it",
            "openai/gpt-oss-120b",
            "llama-3.1-8b-instant"
            
            
        ]

        chain = None
        for model_name in model_candidates:
            try:
                llm = ChatGroq(model=model_name, api_key=os.environ.get("GROQ_API_KEY"))
                chain = prompt_template | llm | parser
                final_result = chain.invoke({})
                break  # Success, break out of loop
            except Exception as e:
                print(f"In Resume Parsing Model {model_name} failed: {e}")
                continue

        if chain is None:
            raise RuntimeError("All models failed for resume parsing")

        # Extract email & store result
        parsed_data = final_result.model_dump()
        email = parsed_data.get("Email ID", f"unknown_{len(parsed_results)}")
        parsed_results.append({email: parsed_data})

    # ✅ Return only updated key (LangGraph best practice)
    return {"Resume_parsed": parsed_results}



graph = StateGraph(Evaluation_State)

graph.add_node(Resume_parsing_node,'Resume_parsing_node')
graph.add_edge(START,'Resume_parsing_node')
graph.add_edge('Resume_parsing_node',END)
cv_parsing_workflow = graph.compile()
# initial_state ={"Resume_text": mohsin_resume}
# final_state = cv_parsing_workflow.invoke(initial_state)

################################################     JD Parsing workflow   ############################################


    
def Jd_parsing_node(state:Evaluation_State):
    JD_text = state['JD_text']
    JD_prsing_prompt = state['JD_prsing_prompt']

    parser = PydanticOutputParser(pydantic_object=JD_Parsed)

    prompt_template = ChatPromptTemplate.from_messages([
            SystemMessage(content=f"{JD_prsing_prompt}\n"),
            HumanMessage(content=(
                f"{JD_text}\n\n"
                f"{parser.get_format_instructions()}"
            ))
        ])
    
    model_candidates = [
    "gemma2-9b-it",
    "openai/gpt-oss-120b",
    "llama-3.1-8b-instant"]

    chain = None
    for model_name in model_candidates:
        try:
            llm = ChatGroq(model=model_name, api_key=os.environ.get("GROQ_API_KEY"))
            chain = prompt_template | llm | parser
            final_result = chain.invoke({})
            break  # Success, break out of loop
        except Exception as e:
            print(f"In JD Parsing Model {model_name} failed: {e}")
            continue
    state['JD_parsed'] = final_result   #.output
    return state

graph = StateGraph(Evaluation_State)
graph.add_node(Jd_parsing_node,'Jd_parsing_node')
graph.add_edge(START,'Jd_parsing_node')
graph.add_edge('Jd_parsing_node',END)
JD_parsing_workflow = graph.compile()

###################################################   Evaluation workflow    ######################################################


def Evaluate_node(state: Evaluation_State):
    JD = state['JD_parsed']
    CV_list= state['Resume_parsed']
    Evaluation_prompt = state['Evaluation_prompt']

    parser = PydanticOutputParser(pydantic_object=Scores)
    Score=[]
    for CV in CV_list:
        email =list(CV.keys())[0]
        CV = list(CV.values())[0]
        print(email)


        prompt_template = ChatPromptTemplate.from_messages([
            SystemMessage(content=f"{Evaluation_prompt}\n"),
            HumanMessage(content=(
                f"This is Job Description object {JD}\n\n"
                f"This is Resume object {CV}\n\n"
                f"{parser.get_format_instructions()}"
            ))
        ])
        try:
            llm = ChatGroq(
                model="openai/gpt-oss-120b",
                # model="llama-3.1-8b-instant",
                api_key=os.environ.get("GROQ_API_KEY"),
                temperature=0.1
            )

            chain = prompt_template | llm | parser

            final_result = chain.invoke({
                'jd_parsed': JD,
                'resume_parsed': CV,
                'Evaluation_prompt': Evaluation_prompt
            })
            result = final_result.model_dump()
        except Exception as e:
                print(f'Errore with invoking now trying with llama-3.1-8b-instant {e} ')
                llm = ChatGroq(
                # model="openai/gpt-oss-20b",
                model="llama-3.1-8b-instant",
                api_key=os.environ.get("GROQ_API_KEY")
                )

                chain = prompt_template | llm | parser

                final_result = chain.invoke({
                    'jd_parsed': JD,
                    'resume_parsed': CV,
                    'Evaluation_prompt': Evaluation_prompt
                })
                result = final_result.model_dump()

        Score.append({email:result})
        print(result)
        print(sum(list(result.values())))

    # state.Scores = final_result.model_dump()
    return {'scores':Score}


graph = StateGraph(Evaluation_State)                        
graph.add_node(Jd_parsing_node,'Jd_parsing_node')
graph.add_node(Resume_parsing_node,'Resume_parsing_node')
graph.add_node(Evaluate_node,'Evaluate_node')


graph.add_edge(START,'Jd_parsing_node')
graph.add_edge(START,'Resume_parsing_node')

graph.add_edge('Jd_parsing_node','Evaluate_node')
graph.add_edge('Resume_parsing_node','Evaluate_node')

graph.add_edge('Evaluate_node',END)
end_to_end_workflow = graph.compile()

