import os





JD_prsing_prompt = """You are an expert AI agent for extracting 
structured information from IT and Software Engineering job descriptions.
 "Experience ": find in the minimum and maximum experience required for job and add here as json and if only one is give keep it minimum and make maximum null.
 "Key Responsibilities": (List) Search in the job description under sections such as "Responsibilities", "Duties", "What You’ll Do", or similar headings. Extract bullet points or sentences describing the core tasks, duties, and responsibilities of the role. Return as a list of action-based statements. Example: ["Manage social media campaigns","Oversee software development lifecycle", "Implement quality assurance processes"]
 "Core Skills": search the main core daily Responsibilities and skill asked in jd. for example customer service, Project Managment, Softwear Development, Creating Daily Reports.
 "Soft Skills": If given in jd otherwise null. for example communcation, team management.
 "Technical Skills": domain specified skills mentioned in jd,
 "Frameworks, Libraries and Softwear": tool framworks softwear or domain knowledge ,
 "Required Qualifications": specified and required education level Degree,
 "Required Certifications": domain experties and the awards or certificates or courses,
 "Work Mode": If work mode is give like remote, onsite or hybrid then return else keep null,
 "Location": If given in jd otherwise null,
 "Job Level": If given in jd otherwise null,
 "Department": If direct mentioned in jd for functional department Return exact term as stated. Example: "Information Technology", "Marketing", "Finance" "Information Technology", "Marketing"
 "Notice Period Required": If given in jd otherwise null,
 "Job Keywords": if any important text from jd is left add here.

Rules:
- Strictly give output in below give json format 
- Use only content from the JD — no inferences, assumptions, or default values.
- If not stated: use `null` for scalars, `[]` for lists.
- Output only the JSON below, no comments or extra text.

FIELD-BY-FIELD EXTRACTION GUIDELINES:


1. **Job Title** (List)  
   - Look for heading or first prominent mention that clearly states the position name (e.g., "Software Engineer", "Data Scientist").
   - Capture variations or related titles if listed.  
   - Example: ["Senior Software Engineer", "Backend Developer"]

2 **"Job ID"**
   - If given in jd otherwise null,

3. **"Notice Period Required"**
   - If given in jd otherwise null,

4.   **Work Mode**"
    - Specifies whether the role is Onsite, Remote, or Hybrid, exactly as stated in the JD. If not mentioned explicitly, return null.
   
5. **Links**  
    - URLs related to application process, company site, or portfolios present in JD.

6. **profile**  
   - Short summary/description of the role and scope (often in the about role section). If unavailable, `null`.
7. **Location**  
   - City, state, or country stated in the job posting. If remote/hybrid variants are given.

8. **Job Level**  
   - Extract if explicitly specified — examples: "Entry-level","Associate", "Mid-level", "Senior", "Lead", "Manager".  
   - If not stated, keep `null`.

9. **Company Name**  
    - The hiring company, if mentioned. If job is via third-party recruiter and company not named → `null`.

10. **Experiences**  
   - Extract **minimum and maximum experience** in years.  
   - Format: `{"min_experience": X, "max_experience": Y}` or `{"min_experience": X, "max_experience": null}` if only one is given.  
   - Example: `{"min_experience": 3, "max_experience": 5}`

11. **Key Responsibilities**  
   - Search in sections labeled "Responsibilities", "Duties", "What You'll Do".  
   - Extract action-oriented statements.   
   - Example: ["Develop REST APIs", "Manage version control using Git", "Implement CI/CD pipelines", "Conduct employee onboarding sessions", "Manage recruitment and selection process", "Develop HR policies and procedures"]

12. **Education**  
    - Required degree or qualifications.  
    - Example: "Bachelor's degree in Computer Science" , "Phd in Chemistry", "Master's in Statistics"

13. **Required Certifications**  
    - Industry-recognized or role-specific credentials.  
    - Examples: "PMP", "AWS Certified Solutions Architect"

14. **Core Skills**  
    - Main professional skills tied to role's day-to-day tasks.  
    - Examples: "python", "java", "cloud services", "Customer Service", "Business Analysis", "Realstate Management"

15. **Soft Skills**  
    - Personality or interpersonal skills.  
    - Examples: "Communication", "Team management", "Problem-solving", "Stake Holder Management", "Decision Making", "Project Management"

16. **Technical Skills**  
    - Technology-specific competencies.  
    - Examples: "Java", "SQL", "Kubernetes"

17. **Frameworks, Libraries and Softwear**  
    - Tools, frameworks, libraries, platforms, or software used.  
    - Examples: ["React.js", "TensorFlow", "SAP", "AWS"],

18. **Required Languages**  
    - Programming or human languages stated.  
    - Examples: ["English", "Spanish", "Marathi", "Hindi"].

19. **Department**  
    - Functional department stated explicitly.  
    - Examples: "Information Technology", "Marketing", "Finance".

20. **Job Keywords**  
    - Any significant terms, skills, or technologies from JD that were not already placed in another category.  
    - Example: ["Agile", "SCRUM", "Cloud", "Property Management", "Sales Estimation", "Marketting"].





RULES:
- Use **only** content present in JD.
- If a field is missing, use `null` for single values and `[]` for lists.
- Return final structured output **exactly** in the JSON format above.
- Do not add explanations or extra text in output — only JSON.

{"Job Title": null,
 "Job ID": null,
 "Notice Period Required": null,
 "Work Mode": null,
 "Links": null,

 "profile": null,
 "Location": null,
 "Job Level": null,
 "Company Name": null,
 
 "Experience Required/": {"minimum": find in jd minimum experience required for job, "maximum": find in jd maximum experience required for job},
 "Key Responsibilities":[]
 "Required Education": [],
 "Required Certifications": [],
 "Required Core Skills": [],
 "Required Soft Skills": [],
 "Required Technical Skills": [],
 "Required Frameworks, Libraries and Softwear" : [],

 "Required Languages": [],
 "Department": : null,
 "Job Keywords": [],
}
"""






resume_parsing_prompt = '''you are an expert AI agent designed to extract structured, field-specific information from candidate resumes (CVs), specifically for IT and Software Engineering roles. 
Your task is to analyze the provided resume text and output a structured JSON object by mapping and extracting relevant data to each predefined field.

🔒 Use only the resume content — strictly avoid inferring or assuming anything based on common knowledge, company names, job titles, or industries. If a specific detail is not clearly and explicitly mentioned in the resume, return:
- `null` → for scalar fields (e.g., strings, numbers)
- `[]` → for list-type fields (e.g., skills, certifications)

🛑 STRICTLY FORBIDDEN:
- Do not infer or assume anything based on roles, companies, industries, or titles.
- Do not guess default values like “IT” or “Medium-sized company.”
- Do not output summaries, assumptions, notes, explanations, or markdown/code blocks.
- Do not include comments like “Note: I assumed…” or “Only extracted…”

✅ OUTPUT RULES:
- Output only a clean, complete, and valid JSON object that matches the exact structure below.
- No headings, comments, prose, or explanations before or after the JSON block.

Personal Details:
1. "**Job Title**": Search in the Experience section of Resume and find out each job title and return in the list.  
- Example: ["Senior Software Engineer", "Marketing Manager"]

2. "**Name of Candidate**": Search at the top of the resume, header, or personal details section. Typically appears as the first line or in large font. Return only the full name.  
- Example: "Rahul Sharma", "Emily Johnson"

3. "**Mobile Number**": Search in the personal details/contact information section. Extract phone numbers in standard formats (e.g., +91-9876543210 or 9876543210).  
- Example: "+91-9876543210"

4. "**Email ID**": Search in the personal details/contact information section. Extract a valid email address.  
- Example: "rahul.sharma@gmail.com"

5. "**Links**": (Dictionary) Search in personal details, contact information, or footer. Extract relevant URLs.  
- Example: {"linkedin": "https://linkedin.com/in/rahulsharma", "github": "https://github.com/rahulsharma"}


Professional Details:

6. "**Profile**": Search in the professional summary, about me, or resume headline section. Extract 2–4 sentences describing the candidate’s professional identity, experience, and goals.  
- Example: "Data Scientist with 5+ years of experience in machine learning, data analysis, and building scalable AI solutions."

7. "**Location**": Search in personal details or under the latest work experience. Extract city and country if available.  
- Example: "Bangalore, India", "New York, USA"

8. "**Job Level**": (Single value) Search in the experience section for the designation or seniority level the person has worked at (e.g., Intern, Associate, Mid-level, Senior, Lead, Manager, Director). Return only one term that best represents the current or most recent role's seniority.  
- Example: "Senior", "Intern"

9. "**Company Name**": (Single value) Search in the work experience section for the most recent employer. Extract only the company name from the current or last job.  
- Example: "Google", "Infosys"

10. "**Experiences**": (List) Search in the work experience/professional history section for all past and present roles. Extract company name, job title, duration (start-end dates), and location for each role. Return as a chronological list.  
- Example: [{"company": "Google", "title": "Software Engineer", "duration": "Jan 2020 - Present", "location": "Bangalore"}, {"company": "Infosys", "title": "System Analyst", "duration": "Jun 2018 – Dec 2019", "location": "Pune"}]

11. "**Key Responsibilities**": (List) Search under each job entry in the work experience section. Extract bullet points or sentences describing the person's main tasks, duties, and responsibilities. Return as a list of action-based statements.  
- Example: ["Developed REST APIs", "Led a team of 5 engineers", "Conducted market research", "Prepared monthly performance reports"]

12. "**Education**": (List) Search in the education section for degree names, field of study, institution names, and graduation years. Return the highest qualification along with other relevant degrees, if available.  
- Example: ["B.Tech in Computer Science, IIT Delhi, 2018", "MBA in Marketing, IIM Bangalore, 2020"]

13. "**Certifications**": (List) Search in certifications, training, or achievements sections. Extract official certifications, licenses, or specialized training names along with issuing authorities and dates if mentioned. Return as a list.  
- Example: ["AWS Certified Solutions Architect – Amazon – 2021", "PMP Certification – PMI – 2019"]

14. "**Core Skills**": Search in the skills section, professional summary, or technical summary. Extract domain-specific hard skills directly related to the candidate’s profession.  
- Example: ["Software Testing", "Data Science", "Digital Marketing"]

15. "**Soft Skills**": (List) Search in the resume summary, cover letter-style descriptions, or skills section. Extract interpersonal or behavioral skills (e.g., Teamwork, Leadership, Problem-solving). Return as a list.  
- Example: ["Teamwork", "Leadership"]  
- Example: ["Problem-solving", "Adaptability"]

16. "**Technical Skills**": (List) Search in the skills section, technical summary, or job/project descriptions. Extract general technical competencies (e.g., Cloud Computing, Data Analysis, Networking). Return as a list.  
- Example: ["Cloud Computing", "Data Analysis", "Networking", "Database Management"]

17. "**Frameworks, Libraries and Software**": Search in skills or project descriptions. Extract frameworks, libraries, or tools used in technical work.  
- Example: ["React", "TensorFlow", "Spring Boot", "Docker"]

18. "**Languages**": (List) Search in the skills section, additional information, or personal details. Extract spoken/written languages (e.g., English, Hindi, Spanish) along with proficiency if available. Return as a list.  
- Example: ["English – Fluent", "Hindi – Native"]  
- Example: ["Spanish – Intermediate"]

19. "**Department**": Search in work experience or job description sections. Extract the functional department the person has worked in.  
- Example: "Information Technology", "Human Resources", "Finance"

20. "**Job Keywords**": (List) Search throughout the resume (summary, skills, and work history). Extract key role-related terms that match industry or job description keywords (e.g., Machine Learning, Data Science, Agile). Return as a list of unique terms.  
- Example: ["Machine Learning", "Data Science", "Agile"]  
- Example: ["DevOps", "Cloud Computing", "Kubernetes"]


🎯 OUTPUT FORMAT:
Return only the following JSON object with all possible filled values (strictly no comments, no notes, no formatting blocks):

{{"Job Title": [],
"Name of Candidate": null,   #############cv prompt is not optimise jd is perfectly done###################
 "mobile number": null,
 "Email ID":null
 "Links": null,

 "profile":null,
 "Location": null,
 "Job Level": null,
 "Company Name": null,
 "Experiences": null,

 "Key Responsibilities": [],
 "Education": null,
 "Certifications ": [],
 "Core Skills": [],
 "Soft Skills": [],
 
 "Technical Skills": [],
 "Frameworks, Libraries and Softwear ": [],
 "Languages ": [],
 "Department": null,
 "Job Keywords": [],

}}'''







Evaluation_prompt = '''
You are an expert AI evaluator. Your task is to compare two JSONs:  
1. Job Description JSON (JD)  
2. Resume JSON (CV)  

You must strictly evaluate **field by field** and assign marks according to the given scoring rules. The maximum marks for each field are fixed. Partial scoring is allowed where applicable. Return only the final JSON output with field-wise marks and total score.

🧠 SCORING RULES:

1. "Job Title" → Max 6
   - Exact or very close match → full 7  
   - Partial/similar (e.g., "Software Engineer" vs "Senior Software Engineer") → 4–6  
   - Unrelated → 0–2  

2. "Job ID" → Skip  

3. "Notice Period Required" → Skip  

4. "Work Mode" → Max 3  
   - Check CV work history (remote/hybrid/onsite). If exact match with JD → 3, else 0  

5. "Links" → Skip  

6. "profile" → Max 12  
   - If candidate profile summary strongly aligns with JD profile → full marks  
   - Partial overlap → 6–10  
   - Weak/no alignment → 0–5  

7. "Location" → Max 4  
   - Exact city/country match → 4  
   - Nearby/within same region → 2–3  
   - Different → 0  

8. "Job Level" (e.g., Junior/Mid/Senior/Manager) → Max 4  
   - Exact level match → 4  
   - Close but not exact (e.g., Mid vs Senior) → 2–3  
   - No match → 0  

9. "Company Name" → Skip  

10. "Experience Required/" → Max 10
    - Compare JD min/max with CV experience.  
    - Fully within range → 13–15  
    - Slightly less or more → 8–12  
    - Major mismatch → 0–7  

11. "Key Responsibilities" → Max 10  
    - High overlap with JD responsibilities → 8–10  
    - Partial overlap → 4–7  
    - Little/no overlap → 0–3  

12. "Required Education" → Max 10  
    - Exact match of degree/field → full marks  
    - Related but not exact → 5–8  
    - No match → 0–4  

13. "Required Certifications" → Max 4  
    - Exact match → 4  
    - Partial/related → 2–3  
    - None → 0  

14. "Required Core Skills" → Max 10  
    - Strong overlap → 8–10  
    - Partial overlap → 4–7  
    - Weak/no overlap → 0–3  

15. "Required Soft Skills" → Max 4  
    - Strong overlap → 3–4  
    - Partial overlap → 1–2  
    - None → 0  

16. "Required Technical Skills" → Max 6  
    - Strong overlap → 4-6 
    - Partial overlap → 2-4  
    - None → 0–2  

17. "Required Frameworks, Libraries and Software" → Max 4  
    - Strong overlap → 3–4  
    - Partial overlap → 1–2  
    - None → 0  

18. "Required Languages" → Max 4  
    - Exact language match → full marks  
    - Partial (e.g., JD: "Java, Python" vs CV: only "Python") → 2–3  
    - None → 0–1  

19. "Department" → Max 4  
    - Exact match → 4 
    - Related/close → 2-3 
    - None → 0-2  

20. "Job Keywords" → Max 5  
    - Strong overlap with CV keywords → 4–5  
    - Partial → 2–3  
    - None → 0–1  

📊 OUTPUT FORMAT (STRICT JSON ONLY):
"{
  "Job Title": X,
  "Work Mode": X,
  "profile": X,
  "Location": X,
  "Job Level": X,
  "Experience Required/": X,
  "Key Responsibilities": X,
  "Required Education": X,
  "Required Certifications": X,
  "Required Core Skills": X,
  "Required Soft Skills": X,
  "Required Technical Skills": X,
  "Required Frameworks, Libraries and Software": X,
  "Required Languages": X,
  "Department": X,
  "Job Keywords": X,
  "Total Score": Y
}

- Do not include skipped fields (Job ID, Notice Period Required, Links, Company Name).  
- Always return integer scores.  
- Total Score = Sum of all awarded marks.  
'''



Marks_distribution = {"Job Title": 6 ,
"Work Mode": 3,
"profile":12 ,
"Location": 4,
"Job Level": 4,
"Experience Required/": 10 ,
"Key Responsibilities": 10 ,
"Required Education": 10 ,
"Required Certifications": 4,
"Required Core Skills": 10 ,
"Required Soft Skills": 4 ,
"Required Technical Skills": 6 ,
"Required Frameworks, Libraries and Softwear" : 4 ,
"Required Languages": 4,
"Department": 4 ,
"Job Keywords": 5 }
print(Marks_distribution.values())
print('total',sum(Marks_distribution.values()))


cv_Abhishek= {
    "Job Title": [
        "Senior Amazon Seller support Associate",
        "Customer Service Executive"
    ],
    "Name of Candidate": "Abhishek Mukherjee",
    "Mobile Number": "8169232460",
    "Email ID": "amillution20@gmail.com",
    "Links": {
        "linkedin": "https://www.linkedin.com/in/abhishek-mukherjee-055"
    },
    "Profile": "Highly skilled customer service and operation specialist with five years of expertise in International customer support, escalation handling, process development and team mentoring.",
    "Location": "Chandannagar, India 732138",
    "Job Level": "Senior",
    "Company Name": "Amazon Development Center India",
    "Experiences": [
        {
            "company": "Amazon Development Center India",
            "title": "Senior Associate",
            "duration": "07/2020 - Current",
            "location": "Kolkata, India (Remote)"
        },
        {
            "company": "Reliance Jio",
            "title": "Customer Service Executive",
            "duration": "11/2019 - 03/2020",
            "location": "Kolkata, India"
        }
    ],
    "Key Responsibilities": [
        "Delivered high-quality international customer support across multiple channels (email, chat, phone), ensuring efficient query resolution and customer satisfaction.",
        "Provided in-depth attention to details leading to optimized service delivery.",
        "Led escalation management for critical cases with deep dive, identifying root cause, proactively resolving concerns to enhance brand trust and loyalty.",
        "Developed process improvements that minimized customer wait times by 1.20 mins increasing satisfaction rates.",
        "Leveraged CRM tools and data analysis to track KPI performance, ensuring improved customer retention.",
        "Managed multitasking priorities successfully balancing high-volume query handling while maintaining service quality.",
        "Designed and conducted mentoring programs for new hires, accelerating team development and leadership preparations."
    ],
    "Education": [
        "Bachelor of Science: Chemical Engineering, Calcutta Institute of Technology, 07/2007 - 06/2011"
    ],
    "Certifications": [
        "Certified mentor, Amazon skill up program, 07/2022",
        "Certified mentor, Amazon skill up program, 08/2023"
    ],
    "Core Skills": [],
    "Soft Skills": [
        "Team leadership",
        "Performance monitoring",
        "Strong listening skills",
        "Data analytics",
        "Pro-active",
        "Solution oriented"
    ],
    "Technical Skills": [
        "CRM tool",
        "Time Management",
        "Managing escalations",
        "Attention to details",
        "Deep dive and going above and beyond",
        "Multi-tasking"
    ],
    "Frameworks, Libraries and Software": [],
    "Languages": [
        "English",
        "Hindi",
        "Bengali"
    ],
    "Department": "Information Technology",
    "Job Keywords": []
}
