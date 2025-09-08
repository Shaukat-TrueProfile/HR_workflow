# from flask import Flask, render_template, request, redirect, url_forextract_pdf_text
import os
from typing import List, Dict, Any
from fastapi import FastAPI, File, UploadFile, HTTPException
import traceback
from fastapi import Form
from typing import Optional
from werkzeug.utils import secure_filename
from src.utils import extract_word_text, extract_pdf_image_text, extract_pdf_text
from src.Workflow import cv_parsing_workflow, JD_parsing_workflow ,end_to_end_workflow
from src.prompts_for_workflow  import JD_prsing_prompt,Evaluation_prompt,resume_parsing_prompt
from Experiments.loging import logger, flush_handlers  # use our configured logger

app = FastAPI()


@app.post("/parse-multiple-cv/")
async def upload_multiple_pdfs(files: List[UploadFile] = File(...)):
    try:
        if not files:
            logger.warning("No files uploaded.")
            raise HTTPException(status_code=400, detail="No files were uploaded.")

        logger.info(f"Received request to upload {len(files)} files.")

        # Read files
        contents = []
        for idx, file in enumerate(files, start=1):
            try:
                logger.info(f"Reading file {idx}: {file.filename}")
                file_bytes = await file.read()
                if not file_bytes:
                    logger.error(f"File {file.filename} is empty.")
                    raise ValueError(f"File {file.filename} is empty.")
                contents.append(file_bytes)
            except Exception as e:
                logger.error(f"Error reading file {file.filename}: {str(e)}")
                continue

        if not contents:
            logger.error("All uploaded files were empty or invalid.")
            raise HTTPException(status_code=400, detail="All uploaded files were invalid or empty.")

        # Extract text from files
        text_list = []
        for idx, content in enumerate(contents, start=1):
            try:
                logger.info(f"Extracting text from file {idx}")
                extracted_text = extract_pdf_text(content)
                text_list.append(extracted_text)
            except Exception as e:
                logger.error(f"Error extracting text from file {idx}: {str(e)}")
                text_list.append("Error extracting text")

        # Prepare data for workflow
        data = {
            "Resume_text": text_list,
            "resume_parsing_prompt": resume_parsing_prompt
        }

        # Run workflow
        try:
            logger.info("Invoking CV parsing workflow.")
            final_state = cv_parsing_workflow.invoke(data)
            logger.info("CV parsing workflow completed successfully.")
        except Exception as e:
            logger.error(f"Error invoking CV parsing workflow: {str(e)}")
            logger.debug(traceback.format_exc())
            raise HTTPException(status_code=500, detail="Error during CV parsing workflow execution.")

        return {"uploaded": final_state.get('Resume_parsed', [])}

    except HTTPException as http_err:
        raise http_err
    except Exception as e:
        logger.error(f"Unexpected error: {str(e)}")
        logger.debug(traceback.format_exc())
        raise HTTPException(status_code=500, detail="Internal Server Error")
    


@app.post("/parse-jd/")
async def parse_job_description(jd_text: str = Form(None)):
    """
    Accepts either a single PDF file OR raw JD text.
    """
    logger.info("Received request to parse job description.")

    if not jd_text:
        return {"error": "Please provide a text."}

    text = None

    try:
        # Case 1: PDF file uploaded

        if jd_text:
            logger.info("Processing raw JD text input.")
            text = jd_text.strip()

        # Parse using workflow
        if text:
            logger.info("Starting JD parsing workflow.")
            initial_state = {"JD_text": text,'JD_prsing_prompt':JD_prsing_prompt}
            final_state = JD_parsing_workflow.invoke(initial_state)  # Assuming you have JD_workflow
            logger.info("JD parsing completed.")
            return final_state['JD_parsed']
        else:
            return {"error": "No text extracted or provided."}

    except Exception as e:
        logger.error(f"Error __ parsing job description: {e}")
        return {"error": str(e)}
    
###################################

@app.post("/Evaluate-Candidates/")
async def evaluate_candidates(
    cv: List[UploadFile] = File(...),
    jd: str = Form(...) ):
    """
    Accepts either a single PDF file OR raw JD text.
    """
    try:
        if not cv:
            logger.warning("No files uploaded.")
            raise HTTPException(status_code=400, detail="No files were uploaded.")

        logger.info(f"Received request to upload {len(cv)} files.")

        # Read files
        contents = []
        for idx, file in enumerate(cv, start=1):
            try:
                logger.info(f"Reading file {idx}: {file.filename}")
                file_bytes = await file.read()
                if not file_bytes:
                    logger.error(f"File {file.filename} is empty.")
                    raise ValueError(f"File {file.filename} is empty.")
                contents.append(file_bytes)
            except Exception as e:
                logger.error(f"Error reading file {file.filename}: {str(e)}")
                continue

        if not contents:
            logger.error("All uploaded files were empty or invalid.")
            raise HTTPException(status_code=400, detail="All uploaded files were invalid or empty.")

        # Extract text from files
        cv_list = []
        for idx, content in enumerate(contents, start=1):
            try:
                logger.info(f"Extracting text from file {idx}")
                extracted_text = extract_pdf_text(content)
                cv_list.append(extracted_text)
            except Exception as e:
                logger.error(f"Error extracting text from file {idx}: {str(e)}")
                cv_list.append("Error extracting text")
    except Exception as e:
        print(f'A Errore {e}')


    data = {'JD_text':jd,
        'Resume_text':cv_list,

        'JD_prsing_prompt':JD_prsing_prompt,
        'Evaluation_prompt': Evaluation_prompt,
        'resume_parsing_prompt':resume_parsing_prompt}
    
    result = end_to_end_workflow.invoke(data)
    score = result['scores']


    return {'Scores':score}

#     if not data:
#         return {"error": "Please provide a text."}
#     sc =[]
#     jd = data.get("jd", {})
#     cvs = data.get("cvs", [])
#     for i in cvs:
#         data = {'JD': jd,'CV':i,'Evaluate_prompt':Evaluation_prompt}

#         state = Evaluate_workflow.invoke(data)
#         sc.append(state['Scores'])
#     return sc
###################################
    # return {
    #     "jd_received": jd,
    #     "num_candidates": len(cvs),
    #     "candidates_received": cvs
    # }

    # try:
    #     # Case 1: PDF file uploaded

    #     if jd_text:
    #         logger.info("Processing raw JD text input.")
    #         text = jd_text.strip()


    

    #     # Parse using workflow
    #     if text:
    #         logger.info("Starting JD parsing workflow.")
    #         initial_state = {"JD_text": text,'JD_prsing_prompt':JD_prsing_prompt}
    #         final_state = JD_parsing_workflow.invoke(initial_state)  # Assuming you have JD_workflow
    #         logger.info("JD parsing completed.")
    #         return final_state['JD_parsed']
    #     else:
    #         return {"error": "No text extracted or provided."}

    # except Exception as e:
    #     logger.error(f"Error __ parsing job description: {e}")
    #     return {"error": str(e)}
