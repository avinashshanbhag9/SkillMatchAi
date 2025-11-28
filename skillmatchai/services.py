import os
import json
import fitz
import docx
import random

# --- The "Expert System" Knowledge Base ---

# A detailed database mapping specific job roles to their required skill sets.
# This structure covers all the roles you requested. It is easily expandable.
JOB_ROLES_DATABASE = {
    # Software Development & Engineering
    'software_engineer': {
        'title': 'Software Engineer / Developer',
        'keywords': {'software engineer', 'software developer'},
        'skill_groups': {
            'Core Programming': ['python', 'java', 'c++', 'c#', 'go', 'rust', 'scala'],
            'Data Structures & Algorithms': ['data structures', 'algorithms', 'problem-solving'],
            'Web Technologies': ['api', 'restful api', 'microservices', 'html', 'css'],
            'Databases': ['sql', 'nosql', 'mysql', 'postgresql', 'mongodb'],
            'DevOps & Tools': ['git', 'docker', 'kubernetes', 'ci/cd', 'jenkins']
        }
    },
    'frontend_developer': {
        'title': 'Frontend Developer',
        'keywords': {'frontend developer', 'front-end developer'},
        'skill_groups': {
            'Core Web Languages': ['html', 'css', 'javascript', 'typescript'],
            'Frameworks/Libraries': ['react', 'angular', 'vue.js', 'next.js', 'jquery'],
            'Styling & Tools': ['sass', 'less', 'bootstrap', 'webpack', 'babel'],
            'UI/UX Principles': ['responsive design', 'ui/ux', 'user interface'],
            'Version Control': ['git', 'github']
        }
    },
    'backend_developer': {
        'title': 'Backend Developer',
        'keywords': {'backend developer', 'back-end developer'},
        'skill_groups': {
            'Server-Side Languages': ['python', 'java', 'c#', 'node.js', 'go', 'ruby'],
            'Frameworks': ['flask', 'django', 'spring boot', 'express.js', 'ruby on rails'],
            'Databases': ['sql', 'nosql', 'mysql', 'postgresql', 'mongodb', 'redis'],
            'API Design': ['api', 'restful api', 'graphql', 'microservices'],
            'Cloud & DevOps': ['docker', 'kubernetes', 'aws', 'azure', 'ci/cd']
        }
    },
    'full_stack_developer': {
        'title': 'Full Stack Developer',
        'keywords': {'full stack developer', 'full-stack developer'},
        'skill_groups': {
            'Frontend': ['html', 'css', 'javascript', 'typescript', 'react', 'angular', 'vue.js'],
            'Backend': ['node.js', 'python', 'java', 'flask', 'django', 'express.js'],
            'Databases': ['mongodb', 'postgresql', 'mysql', 'sql', 'nosql'],
            'DevOps': ['git', 'docker', 'aws', 'ci/cd'],
            'APIs': ['restful api', 'graphql']
        }
    },
    'mobile_developer': {
        'title': 'Mobile App Developer',
        'keywords': {'mobile app developer', 'android developer', 'ios developer'},
        'skill_groups': {
            'Core Platforms': ['android', 'ios', 'swift', 'kotlin', 'java'],
            'Cross-Platform': ['react native', 'flutter', 'dart', 'xamarin'],
            'Mobile UI/UX': ['ui/ux', 'user interface', 'xcode', 'android studio'],
            'Tools': ['git', 'api']
        }
    },
    'devops_engineer': {
        'title': 'DevOps Engineer',
        'keywords': {'devops engineer', 'sre', 'site reliability engineer'},
        'skill_groups': {
            'CI/CD': ['jenkins', 'gitlab ci', 'github actions', 'ci/cd'],
            'Containerization': ['docker', 'kubernetes'],
            'Infrastructure as Code (IaC)': ['terraform', 'ansible', 'puppet', 'chef'],
            'Cloud Platforms': ['aws', 'azure', 'gcp'],
            'Scripting & OS': ['bash', 'python', 'powershell', 'linux']
        }
    },
    'qa_engineer': {
        'title': 'QA / Test Engineer',
        'keywords': {'qa engineer', 'test engineer', 'automation engineer'},
        'skill_groups': {
            'Automation Tools': ['selenium', 'cypress', 'playwright', 'postman'],
            'Testing Frameworks': ['jest', 'junit', 'pytest', 'nunit'],
            'Types of Testing': ['manual testing', 'automated testing', 'performance testing', 'load testing', 'regression testing'],
            'Core Skills': ['test cases', 'bug tracking', 'jira', 'sql']
        }
    },
    'data_scientist': {
        'title': 'Data Scientist',
        'keywords': {'data scientist', 'machine learning engineer', 'ai engineer'},
        'skill_groups': {
            'Programming': ['python', 'r', 'sql'],
            'ML/DL Frameworks': ['tensorflow', 'pytorch', 'scikit-learn', 'keras'],
            'Data Tools': ['pandas', 'numpy', 'jupyter', 'spark'],
            'Core Concepts': ['statistics', 'machine learning', 'deep learning', 'data analysis', 'nlp'],
            'Visualization': ['tableau', 'power bi', 'matplotlib', 'seaborn']
        }
    },
    'data_engineer': {
        'title': 'Data Engineer',
        'keywords': {'data engineer', 'big data engineer'},
        'skill_groups': {
            'Core Programming': ['python', 'java', 'scala', 'sql'],
            'Big Data Technologies': ['hadoop', 'spark', 'kafka', 'hive'],
            'ETL & Data Warehousing': ['etl', 'data warehousing', 'airflow', 'snowflake', 'redshift'],
            'Cloud Platforms': ['aws', 'azure', 'gcp'],
            'Databases': ['sql', 'nosql', 'postgresql', 'cassandra']
        }
    },
    'cybersecurity_analyst': {
        'title': 'Cybersecurity Analyst',
        'keywords': {'cybersecurity analyst', 'security analyst', 'soc analyst'},
        'skill_groups': {
            'Security Tools': ['siem', 'splunk', 'wireshark', 'nessus', 'metasploit'],
            'Core Concepts': ['network security', 'incident response', 'vulnerability assessment', 'firewall', 'encryption'],
            'Standards & Frameworks': ['owasp', 'nist', 'iso 27001', 'hipaa', 'gdpr'],
            'Scripting': ['python', 'bash', 'powershell']
        }
    },
    'project_manager': {
        'title': 'IT Project Manager',
        'keywords': {'project manager', 'program manager'},
        'skill_groups': {
            'Methodologies': ['agile', 'scrum', 'waterfall', 'kanban'],
            'Tools': ['jira', 'asana', 'trello', 'microsoft project'],
            'Core Competencies': ['stakeholder management', 'risk management', 'budgeting', 'scheduling', 'scope management'],
            'Certifications': ['pmp', 'prince2', 'csm', 'certified scrummaster']
        }
    },
    # This structure can be expanded with all 70+ roles by following the pattern.
}

# A database of specific advice tied to missing skills.
SKILL_RECOMMENDATIONS = {
    'python': "Expand on your Python projects, detailing the libraries used (e.g., Pandas, Flask) and the problems solved.",
    'react': "A portfolio with live links to your React projects is essential. If you don't have one, create a small project and host it on Netlify or Vercel.",
    'aws': "Cloud skills are in high demand. Consider an AWS Certified Cloud Practitioner certification to validate your knowledge.",
    'docker': "Showcase your DevOps skills by mentioning how you've used Docker to containerize applications, ensuring consistency across environments.",
    'sql': "Strengthen your database skills by detailing complex queries you've written or how you've optimized database performance.",
    'agile': "Describe your specific role within an Agile team (e.g., participating in stand-ups, sprint planning, retrospectives) to show practical experience.",
    'jira': "Mentioning experience with Jira is crucial for management and development roles, as it's the industry standard for ticket and project tracking.",
    'stakeholder management': "Provide a concrete example using the STAR method: describe a challenging stakeholder situation and how you successfully navigated it to achieve project goals.",
    'machine learning': "Detail the ML models you've built (e.g., regression, classification), the datasets used, and the accuracy you achieved."
}

def extract_text_from_file(file_path, filename):
    # This function remains the same
    text = ""
    try:
        if filename.endswith(".pdf"):
            with fitz.open(file_path) as doc:
                for page in doc:
                    text += page.get_text()
        elif filename.endswith(".docx"):
            doc = docx.Document(file_path)
            for para in doc.paragraphs:
                text += para.text + "\n"
        return text
    except Exception as e:
        print(f"Error extracting text from {filename}: {e}")
        return ""

def get_expert_mock_analysis(resume_text, job_description_text):
    """
    The Expert System Mock Analyzer. It identifies a specific job role and provides
    a detailed, structured report based on its internal knowledge base.
    """
    print("--- USING EXPERT MOCK ANALYSIS ---")
    
    resume_lower = resume_text.lower()
    jd_lower = job_description_text.lower()

    # 1. Identify the specific job role from the job description
    identified_role_key = None
    for key, data in JOB_ROLES_DATABASE.items():
        if any(keyword in jd_lower for keyword in data['keywords']):
            identified_role_key = key
            break
            
    if not identified_role_key:
        return {
            "ats_score": random.randint(30, 40),
            "missing_skills_by_category": {"Error": ["Could not identify a specific IT role in the job description."]},
            "improvement_recommendations": ["Please provide a job description for a standard IT or business role."]
        }
        
    role_data = JOB_ROLES_DATABASE[identified_role_key]
    
    # 2. Extract all required skills for that role
    required_skills = set()
    for group in role_data['skill_groups'].values():
        required_skills.update(group)
        
    # 3. Find matched skills and calculate score
    found_skills = {skill for skill in required_skills if skill in resume_lower}
    missing_skills = required_skills - found_skills
    score = int((len(found_skills) / len(required_skills)) * 100) if required_skills else 0
    score = min(98, score + random.randint(0, 5))

    # 4. Structure the missing skills by their original category
    missing_skills_by_category = {}
    for group_name, group_skills in role_data['skill_groups'].items():
        missing_in_group = [skill for skill in group_skills if skill in missing_skills]
        if missing_in_group:
            missing_skills_by_category[group_name] = [skill.title() for skill in missing_in_group]

    # 5. Build a unique and highly relevant recommendations list
    recommendations = []
    # Add score-based feedback
    if score >= 90:
        recommendations.append(f"Outstanding match for a {role_data['title']} role. Focus on preparing for interviews.")
    elif score >= 70:
        recommendations.append(f"Strong profile for a {role_data['title']} role. Tailoring your resume with a few more keywords from the job description will make you a top candidate.")
    else:
        recommendations.append(f"Good foundation, but your resume needs significant tailoring for this {role_data['title']} position. Focus on the missing skills.")

    # Add specific advice for missing skills
    for skill in sorted(list(missing_skills), key=len, reverse=True)[:3]: # Top 3 missing
        if skill in SKILL_RECOMMENDATIONS:
            recommendations.append(SKILL_RECOMMENDATIONS[skill])
    recommendations.append("Always quantify your achievements with metrics to demonstrate tangible impact (e.g., 'Increased performance by 15%').")

    return {
        "ats_score": score,
        "missing_skills_by_category": missing_skills_by_category, # This is the new structured output
        "improvement_recommendations": list(set(recommendations))
    }