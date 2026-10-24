import os
import re
from typing import Dict, List, Any, Optional, Tuple
from django.utils import timezone
from django.db import transaction


# Comprehensive predefined skill database with categories, canonical names, and regex aliases
SKILL_TAXONOMY = {
    # Programming Languages
    'python': {'name': 'Python', 'category': 'PROGRAMMING', 'aliases': [r'\bpython\b', r'\bpython3\b', r'\bpy\b']},
    'c': {'name': 'C', 'category': 'PROGRAMMING', 'aliases': [r'\bc\b(?!\+\+|#|\w)'], 'context_required': True},
    'c++': {'name': 'C++', 'category': 'PROGRAMMING', 'aliases': [r'\bc\+\+\b', r'\bcpp\b']},
    'c#': {'name': 'C#', 'category': 'PROGRAMMING', 'aliases': [r'\bc#\b', r'\bc-sharp\b']},
    'java': {'name': 'Java', 'category': 'PROGRAMMING', 'aliases': [r'\bjava\b(?!script)']},
    'javascript': {'name': 'JavaScript', 'category': 'PROGRAMMING', 'aliases': [r'\bjavascript\b', r'\bjs\b', r'\bes6\b']},
    'typescript': {'name': 'TypeScript', 'category': 'PROGRAMMING', 'aliases': [r'\btypescript\b', r'\bts\b']},
    'go': {'name': 'Go', 'category': 'PROGRAMMING', 'aliases': [r'\bgolang\b', r'\bgo\s+language\b', r'\bgo\s+lang\b']},
    'rust': {'name': 'Rust', 'category': 'PROGRAMMING', 'aliases': [r'\brust\b', r'\brustlang\b']},
    'kotlin': {'name': 'Kotlin', 'category': 'PROGRAMMING', 'aliases': [r'\bkotlin\b']},
    'swift': {'name': 'Swift', 'category': 'PROGRAMMING', 'aliases': [r'\bswift\b']},
    'php': {'name': 'PHP', 'category': 'PROGRAMMING', 'aliases': [r'\bphp\b']},
    'ruby': {'name': 'Ruby', 'category': 'PROGRAMMING', 'aliases': [r'\bruby\b', r'\bruby\s+on\s+rails\b']},
    'sql': {'name': 'SQL', 'category': 'PROGRAMMING', 'aliases': [r'\bsql\b', r'\bstructured\s+query\s+language\b']},
    'r': {'name': 'R', 'category': 'PROGRAMMING', 'aliases': [r'\br\s+programming\b', r'\br\s+language\b']},
    'dart': {'name': 'Dart', 'category': 'PROGRAMMING', 'aliases': [r'\bdart\b']},
    'matlab': {'name': 'MATLAB', 'category': 'CORE', 'aliases': [r'\bmatlab\b']},
    'bash': {'name': 'Bash / Shell', 'category': 'PROGRAMMING', 'aliases': [r'\bbash\b', r'\bshell\s+scripting\b', r'\bzsh\b']},

    # Web & Frontend / Backend Development
    'html': {'name': 'HTML', 'category': 'WEB_DEV', 'aliases': [r'\bhtml\b', r'\bhtml5\b']},
    'css': {'name': 'CSS', 'category': 'WEB_DEV', 'aliases': [r'\bcss\b', r'\bcss3\b']},
    'django': {'name': 'Django', 'category': 'WEB_DEV', 'aliases': [r'\bdjango\b', r'\bdjango\s+rest\s+framework\b', r'\bdrf\b']},
    'fastapi': {'name': 'FastAPI', 'category': 'WEB_DEV', 'aliases': [r'\bfastapi\b', r'\bfast-api\b']},
    'flask': {'name': 'Flask', 'category': 'WEB_DEV', 'aliases': [r'\bflask\b']},
    'react': {'name': 'React', 'category': 'WEB_DEV', 'aliases': [r'\breact\b', r'\breact\.?js\b', r'\breact\s+native\b']},
    'next.js': {'name': 'Next.js', 'category': 'WEB_DEV', 'aliases': [r'\bnext\.?js\b', r'\bnextjs\b']},
    'vue.js': {'name': 'Vue.js', 'category': 'WEB_DEV', 'aliases': [r'\bvue\.?js\b', r'\bvuejs\b', r'\bvue\b']},
    'angular': {'name': 'Angular', 'category': 'WEB_DEV', 'aliases': [r'\bangular\b', r'\bangularjs\b']},
    'node.js': {'name': 'Node.js', 'category': 'WEB_DEV', 'aliases': [r'\bnode\.?js\b', r'\bnodejs\b', r'\bnode\b']},
    'express': {'name': 'Express', 'category': 'WEB_DEV', 'aliases': [r'\bexpress\.?js\b', r'\bexpress\b']},
    'spring boot': {'name': 'Spring Boot', 'category': 'WEB_DEV', 'aliases': [r'\bspring\s+boot\b', r'\bspring\s+framework\b']},
    'tailwind css': {'name': 'Tailwind CSS', 'category': 'WEB_DEV', 'aliases': [r'\btailwind\b', r'\btailwind\s*css\b']},
    'bootstrap': {'name': 'Bootstrap', 'category': 'WEB_DEV', 'aliases': [r'\bbootstrap\b']},
    'rest api': {'name': 'REST API', 'category': 'WEB_DEV', 'aliases': [r'\brest\s+api\b', r'\brestful\b', r'\brest\s+apis\b']},
    'graphql': {'name': 'GraphQL', 'category': 'WEB_DEV', 'aliases': [r'\bgraphql\b']},
    'redux': {'name': 'Redux', 'category': 'WEB_DEV', 'aliases': [r'\bredux\b', r'\bredux\s+toolkit\b']},

    # Databases & Storage
    'postgresql': {'name': 'PostgreSQL', 'category': 'DATABASE', 'aliases': [r'\bpostgresql\b', r'\bpostgres\b', r'\bpsql\b']},
    'mysql': {'name': 'MySQL', 'category': 'DATABASE', 'aliases': [r'\bmysql\b']},
    'mongodb': {'name': 'MongoDB', 'category': 'DATABASE', 'aliases': [r'\bmongodb\b', r'\bmongo\b']},
    'redis': {'name': 'Redis', 'category': 'DATABASE', 'aliases': [r'\bredis\b']},
    'sqlite': {'name': 'SQLite', 'category': 'DATABASE', 'aliases': [r'\bsqlite\b', r'\bsqlite3\b']},
    'firebase': {'name': 'Firebase', 'category': 'DATABASE', 'aliases': [r'\bfirebase\b', r'\bfirestore\b']},
    'elasticsearch': {'name': 'Elasticsearch', 'category': 'DATABASE', 'aliases': [r'\belasticsearch\b']},
    'relational database': {'name': 'Relational Databases', 'category': 'DATABASE', 'aliases': [r'\brelational\s+database(s)?\b', r'\brdbms\b']},

    # Cloud & DevOps
    'aws': {'name': 'AWS', 'category': 'CLOUD', 'aliases': [r'\baws\b', r'\bamazon\s+web\s+services\b', r'\bec2\b', r'\bs3\b', r'\blambda\b']},
    'azure': {'name': 'Azure', 'category': 'CLOUD', 'aliases': [r'\bazure\b', r'\bmicrosoft\s+azure\b']},
    'gcp': {'name': 'GCP', 'category': 'CLOUD', 'aliases': [r'\bgcp\b', r'\bgoogle\s+cloud\b', r'\bgoogle\s+cloud\s+platform\b']},
    'docker': {'name': 'Docker', 'category': 'CLOUD', 'aliases': [r'\bdocker\b', r'\bcontainerization\b', r'\bcontainers\b']},
    'kubernetes': {'name': 'Kubernetes', 'category': 'CLOUD', 'aliases': [r'\bkubernetes\b', r'\bk8s\b']},
    'ci/cd': {'name': 'CI/CD', 'category': 'CLOUD', 'aliases': [r'\bci/cd\b', r'\bcicd\b', r'\bcontinuous\s+integration\b', r'\bgithub\s+actions\b']},
    'linux': {'name': 'Linux', 'category': 'CLOUD', 'aliases': [r'\blinux\b', r'\bubuntu\b']},
    'terraform': {'name': 'Terraform', 'category': 'CLOUD', 'aliases': [r'\bterraform\b']},

    # Tools & Version Control
    'git': {'name': 'Git', 'category': 'OTHER', 'aliases': [r'\bgit\b']},
    'github': {'name': 'GitHub', 'category': 'OTHER', 'aliases': [r'\bgithub\b']},
    'gitlab': {'name': 'GitLab', 'category': 'OTHER', 'aliases': [r'\bgitlab\b']},
    'postman': {'name': 'Postman', 'category': 'OTHER', 'aliases': [r'\bpostman\b']},

    # AI / Machine Learning & Data Science
    'machine learning': {'name': 'Machine Learning', 'category': 'AI_DATA', 'aliases': [r'\bmachine\s+learning\b', r'\bml\b']},
    'deep learning': {'name': 'Deep Learning', 'category': 'AI_DATA', 'aliases': [r'\bdeep\s+learning\b', r'\bdl\b']},
    'pytorch': {'name': 'PyTorch', 'category': 'AI_DATA', 'aliases': [r'\bpytorch\b']},
    'tensorflow': {'name': 'TensorFlow', 'category': 'AI_DATA', 'aliases': [r'\btensorflow\b', r'\btf\b', r'\bkeras\b']},
    'pandas': {'name': 'Pandas', 'category': 'AI_DATA', 'aliases': [r'\bpandas\b']},
    'numpy': {'name': 'NumPy', 'category': 'AI_DATA', 'aliases': [r'\bnumpy\b']},
    'scikit-learn': {'name': 'Scikit-Learn', 'category': 'AI_DATA', 'aliases': [r'\bscikit-learn\b', r'\bsklearn\b']},
    'nlp': {'name': 'NLP', 'category': 'AI_DATA', 'aliases': [r'\bnlp\b', r'\bnatural\s+language\s+processing\b']},
    'computer vision': {'name': 'Computer Vision', 'category': 'AI_DATA', 'aliases': [r'\bcomputer\s+vision\b', r'\bopencv\b', r'\bcv\b']},
    'cnn': {'name': 'CNN', 'category': 'AI_DATA', 'aliases': [r'\bcnn\b', r'\bconvolutional\s+neural\s+network(s)?\b']},
    'generative ai': {'name': 'Generative AI', 'category': 'AI_DATA', 'aliases': [r'\bgenerative\s+ai\b', r'\bgenai\b', r'\bllm(s)?\b', r'\blarge\s+language\s+model(s)?\b', r'\bchatgpt\b', r'\blangchain\b']},

    # Core Engineering & CS Fundamentals
    'data structures & algorithms': {
        'name': 'Data Structures & Algorithms',
        'category': 'CORE',
        'aliases': [r'\bdata\s+structures\s+(and|&)\s+algorithms\b', r'\bdsa\b', r'\bdata\s+structures\b', r'\balgorithms\b']
    },
    'system design': {
        'name': 'System Design',
        'category': 'CORE',
        'aliases': [r'\bsystem\s+design\b', r'\blow\s+level\s+design\b', r'\bhigh\s+level\s+design\b', r'\blld\b', r'\bhld\b']
    },
    'object-oriented programming': {
        'name': 'Object-Oriented Programming (OOP)',
        'category': 'CORE',
        'aliases': [r'\boop(s)?\b', r'\bobject[\s-]oriented\s+programming\b']
    },
    'dbms': {
        'name': 'DBMS',
        'category': 'CORE',
        'aliases': [r'\bdbms\b', r'\bdatabase\s+management\s+systems?\b']
    },
    'operating systems': {
        'name': 'Operating Systems',
        'category': 'CORE',
        'aliases': [r'\boperating\s+systems?\b', r'\bos\s+concepts\b']
    },
    'computer networks': {
        'name': 'Computer Networks',
        'category': 'CORE',
        'aliases': [r'\bcomputer\s+networks?\b', r'\bcomputer\s+networking\b', r'\btcp/ip\b']
    },
    'autocad': {'name': 'AutoCAD', 'category': 'CORE', 'aliases': [r'\bautocad\b']},
    'solidworks': {'name': 'SolidWorks', 'category': 'CORE', 'aliases': [r'\bsolidworks\b']},
    'embedded systems': {'name': 'Embedded Systems', 'category': 'CORE', 'aliases': [r'\bembedded\s+systems\b', r'\bmicrocontrollers\b', r'\barduino\b']},
    'vlsi design': {'name': 'VLSI Design', 'category': 'CORE', 'aliases': [r'\bvlsi\b', r'\bverilog\b', r'\bvhdl\b']},
}


class ResumeAnalyzerService:
    @staticmethod
    def extract_text(file_path: str) -> str:
        """
        Extract text cleanly from PDF, DOCX, or text files.
        """
        if not os.path.exists(file_path):
            return ""

        ext = os.path.splitext(file_path)[1].lower()
        extracted_text = ""

        try:
            if ext == '.pdf':
                try:
                    import pypdf
                    reader = pypdf.PdfReader(file_path)
                    pages_text = []
                    for page in reader.pages:
                        pt = page.extract_text()
                        if pt:
                            pages_text.append(pt)
                    extracted_text = "\n".join(pages_text)
                except Exception:
                    # Fallback raw stream decode
                    with open(file_path, 'rb') as f:
                        raw = f.read().decode('latin-1', errors='ignore')
                        extracted_text = re.sub(r'[\x00-\x08\x0b\x0c\x0e-\x1f]', '', raw)

            elif ext in ['.docx', '.doc']:
                try:
                    import docx
                    doc = docx.Document(file_path)
                    paragraphs = [p.text for p in doc.paragraphs if p.text]
                    for table in doc.tables:
                        for row in table.rows:
                            row_text = [cell.text.strip() for cell in row.cells if cell.text.strip()]
                            if row_text:
                                paragraphs.append(" | ".join(row_text))
                    extracted_text = "\n".join(paragraphs)
                except Exception:
                    with open(file_path, 'rb') as f:
                        extracted_text = f.read().decode('utf-8', errors='ignore')

            else:
                with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                    extracted_text = f.read()

        except Exception:
            extracted_text = ""

        # Normalize whitespace and carriage returns
        cleaned_text = re.sub(r'\r\n|\r', '\n', extracted_text)
        cleaned_text = re.sub(r'[ \t]+', ' ', cleaned_text)
        return cleaned_text.strip()

    @classmethod
    def extract_skills_from_text(cls, text: str) -> List[Dict[str, Any]]:
        """
        Scan resume text and match known technical and domain skills.
        Returns list of matched skill dictionaries with name, category, count, and estimated proficiency.
        """
        if not text:
            return []

        text_lower = text.lower()
        matched_skills = []
        seen_names = set()

        # Check DB skills as well
        from students.models import Skill
        db_skills = list(Skill.objects.all())
        db_skill_map = {s.name.lower(): s for s in db_skills}

        # Match against our taxonomy first
        for key, meta in SKILL_TAXONOMY.items():
            skill_name = meta['name']
            if skill_name.lower() in seen_names:
                continue

            patterns = meta.get('aliases', [r'\b' + re.escape(key) + r'\b'])
            total_occurrences = 0

            for pat in patterns:
                matches = re.findall(pat, text_lower, flags=re.IGNORECASE)
                total_occurrences += len(matches)

            # Special check for 'C' language: require programming context or uppercase 'C' in skill/language block
            if meta.get('context_required'):
                has_context = bool(re.search(r'(programming|languages?|technical\s+skills?|skills?|technologies)[\s\S]{0,120}\bC\b', text, flags=re.IGNORECASE))
                is_in_code_list = bool(re.search(r'(python|java|javascript|cpp|c\+\+)[\s,\|]+C[\s,\|]+(python|java|javascript|cpp|c\+\+|fastapi|django)', text, flags=re.IGNORECASE))
                if not (has_context or is_in_code_list) or total_occurrences == 0:
                    continue

            if total_occurrences > 0:
                # Estimate proficiency
                if total_occurrences >= 4 or re.search(rf'(project|developed|built|experience)[\s\S]{{0,60}}\b{re.escape(key)}\b', text_lower):
                    prof = 'ADVANCED'
                elif total_occurrences >= 2:
                    prof = 'INTERMEDIATE'
                else:
                    prof = 'BEGINNER'

                matched_skills.append({
                    'name': skill_name,
                    'category': meta['category'],
                    'proficiency': prof,
                    'count': total_occurrences
                })
                seen_names.add(skill_name.lower())

        # Also match any extra skills in DB not in taxonomy
        for db_name_lower, db_obj in db_skill_map.items():
            if db_name_lower not in seen_names:
                pat = r'\b' + re.escape(db_name_lower) + r'\b'
                matches = re.findall(pat, text_lower, flags=re.IGNORECASE)
                if matches:
                    matched_skills.append({
                        'name': db_obj.name,
                        'category': db_obj.category,
                        'proficiency': 'INTERMEDIATE' if len(matches) > 1 else 'BEGINNER',
                        'count': len(matches)
                    })
                    seen_names.add(db_name_lower)

        # Sort by occurrences descending
        matched_skills.sort(key=lambda x: x['count'], reverse=True)
        return matched_skills

    @classmethod
    def evaluate_ats_score(cls, text: str, skills: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Evaluate resume quality, section completeness, action verbs, and compute ATS score (0-100).
        """
        score = 0
        feedback = []
        strengths = []
        text_lower = text.lower()

        # 1. Contact Details (Max 15)
        contact_score = 0
        has_email = bool(re.search(r'[\w\.-]+@[\w\.-]+\.\w+', text))
        has_phone = bool(re.search(r'(\+?\d{1,3}[-.\s]?)?\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4}', text) or re.search(r'\+91\d{10}', text))
        has_linkedin = 'linkedin' in text_lower
        has_github = 'github' in text_lower or 'leetcode' in text_lower

        if has_email:
            contact_score += 4
        if has_phone:
            contact_score += 4
        if has_linkedin:
            contact_score += 4
        if has_github:
            contact_score += 3

        score += contact_score
        if contact_score >= 12:
            strengths.append("Complete professional contact links (Email, Phone, LinkedIn/GitHub)")
        else:
            feedback.append("Include your LinkedIn and GitHub / portfolio profiles prominently at the top")

        # 2. Education Section (Max 15)
        has_education = any(w in text_lower for w in ['education', 'b.tech', 'bachelor', 'cgpa', 'percentage', 'cbse'])
        if has_education:
            score += 15
            strengths.append("Clear Education and academic credentials section detected")
        else:
            feedback.append("Add a distinct Education section highlighting degree, institute, and graduation year")

        # 3. Technical Skills Section (Max 25)
        skills_count = len(skills)
        if skills_count >= 8:
            score += 25
            strengths.append(f"Strong skill richness ({skills_count} verified technical skills detected)")
        elif skills_count >= 4:
            score += 18
            strengths.append(f"Good technical skills core ({skills_count} skills detected)")
        elif skills_count > 0:
            score += 10
            feedback.append("Expand your Technical Skills section with more programming languages, databases, and frameworks")
        else:
            feedback.append("No recognized technical skills found. Create a dedicated 'Technical Skills' section")

        # 4. Projects Section (Max 20)
        has_projects = any(w in text_lower for w in ['project', 'projects', 'developed', 'implemented', 'system design'])
        if has_projects:
            score += 20
            strengths.append("Solid Project Experience section with implementation details")
        else:
            feedback.append("Add 2-3 flagship engineering projects with tech stack and live demo or GitHub links")

        # 5. Work Experience / Internships or Hackathons (Max 15)
        has_experience = any(w in text_lower for w in ['internship', 'experience', 'hackathon', 'smart india hackathon', 'sih', 'work experience'])
        if has_experience:
            score += 15
            strengths.append("Practical internship, hackathon, or co-curricular experience highlighted")
        else:
            feedback.append("Include internships, hackathons, or open-source contributions to stand out to recruiters")

        # 6. Action Verbs & Quantifiable Results (Max 10)
        action_verbs = ['developed', 'implemented', 'designed', 'built', 'created', 'optimized', 'managed', 'achieved', 'integrated']
        verb_matches = [v for v in action_verbs if v in text_lower]
        if len(verb_matches) >= 4:
            score += 10
            strengths.append("Effective use of strong action verbs (developed, designed, integrated, etc.)")
        elif len(verb_matches) >= 2:
            score += 6
        else:
            feedback.append("Start bullet points with strong action verbs (e.g. 'Engineered', 'Optimized', 'Deployed')")

        # Cap score at 98
        final_score = min(max(score, 15), 98)

        grade = 'A+' if final_score >= 85 else ('A' if final_score >= 75 else ('B' if final_score >= 60 else 'C'))

        return {
            'ats_score': final_score,
            'grade': grade,
            'word_count': len(text.split()),
            'sections_detected': {
                'contact': contact_score >= 8,
                'education': has_education,
                'skills': skills_count > 0,
                'projects': has_projects,
                'experience': has_experience,
            },
            'strengths': strengths,
            'suggestions': feedback[:4],
        }

    @classmethod
    def extract_tech_knowledge(cls, text: str, skills: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Synthesizes technical knowledge domains, categorized tech stack breakdown,
        and project highlights from resume text and extracted skills.
        """
        text_lower = text.lower()
        skills_set = {s['name'].lower() for s in skills}

        # 1. Categorized Tech Stack Breakdown
        tech_stack = {
            'languages': [],
            'frameworks_web': [],
            'databases': [],
            'cloud_devops': [],
            'ai_data': [],
            'core_cs': [],
            'tools': [],
        }

        category_map = {
            'PROGRAMMING': 'languages',
            'WEB_DEV': 'frameworks_web',
            'DATABASE': 'databases',
            'CLOUD': 'cloud_devops',
            'AI_DATA': 'ai_data',
            'CORE': 'core_cs',
            'OTHER': 'tools',
        }

        for sk in skills:
            cat = sk.get('category', 'OTHER')
            target_key = category_map.get(cat, 'tools')
            tech_stack[target_key].append(sk['name'])

        # 2. Technical Knowledge Domains
        domains = []
        has_frontend = any(s in skills_set for s in ['react', 'next.js', 'vue.js', 'angular', 'html', 'css', 'tailwind css', 'javascript', 'typescript'])
        has_backend = any(s in skills_set for s in ['django', 'fastapi', 'flask', 'node.js', 'express', 'spring boot', 'python', 'java', 'go', 'ruby'])
        has_database = bool(tech_stack['databases'])
        has_ai = any(s in skills_set for s in ['machine learning', 'deep learning', 'pytorch', 'tensorflow', 'cnn', 'nlp', 'computer vision', 'generative ai'])
        has_cloud = any(s in skills_set for s in ['aws', 'azure', 'gcp', 'docker', 'kubernetes', 'ci/cd', 'linux', 'terraform'])
        has_core_cs = any(s in skills_set for s in ['data structures & algorithms', 'system design', 'object-oriented programming (oop)', 'dbms', 'operating systems', 'computer networks'])
        has_embedded = any(s in skills_set for s in ['embedded systems', 'vlsi design', 'matlab', 'autocad', 'solidworks'])

        if has_frontend and (has_backend or has_database):
            domains.append({
                'title': 'Full Stack Web Development',
                'description': 'End-to-end web engineering spanning modern responsive UIs and robust backend/database services.',
                'icon': 'layers',
                'level': 'Advanced' if len(tech_stack['frameworks_web']) >= 3 else 'Proficient'
            })
        elif has_backend or has_database:
            domains.append({
                'title': 'Backend Architecture & APIs',
                'description': 'Designing server-side business logic, relational/NoSQL data persistence, and high-performance RESTful APIs.',
                'icon': 'server',
                'level': 'Proficient'
            })
        elif has_frontend:
            domains.append({
                'title': 'Frontend Engineering',
                'description': 'Building interactive, modern, and accessible user interfaces and web applications.',
                'icon': 'layout',
                'level': 'Proficient'
            })

        if has_ai:
            domains.append({
                'title': 'AI, Machine Learning & Deep Learning',
                'description': 'Practical understanding of model training, neural architectures (CNN/NLP), and data manipulation pipelines.',
                'icon': 'brain',
                'level': 'Advanced' if ('pytorch' in skills_set or 'tensorflow' in skills_set or 'deep learning' in skills_set) else 'Intermediate'
            })

        if has_core_cs:
            domains.append({
                'title': 'Core Computer Science & Algorithms',
                'description': 'Strong algorithmic problem-solving, algorithmic efficiency (DSA), and software design principles.',
                'icon': 'cpu',
                'level': 'Advanced' if 'data structures & algorithms' in skills_set else 'Proficient'
            })

        if has_cloud:
            domains.append({
                'title': 'Cloud & DevOps Infrastructure',
                'description': 'Deployment pipelines, containerization (Docker/K8s), and cloud platform familiarity.',
                'icon': 'cloud',
                'level': 'Intermediate'
            })

        if has_embedded:
            domains.append({
                'title': 'Embedded Systems & Hardware',
                'description': 'Microcontroller programming, hardware-software interfacing, and circuit/system modeling.',
                'icon': 'circuit-board',
                'level': 'Intermediate'
            })

        if domains:
            primary_domain = domains[0]['title']
        else:
            primary_domain = 'General Software Engineering'

        # 3. Extract Projects from Resume text
        extracted_projects = []
        proj_match = re.search(r'(?:projects?|proects?)\s*\n([\s\S]{50,1200}?)(?=\n[A-Z\s]{4,}|\Z)', text, flags=re.IGNORECASE)
        if proj_match:
            proj_block = proj_match.group(1).strip()
            raw_lines = [l.strip() for l in proj_block.split('\n') if l.strip()]
            current_proj = None
            for line in raw_lines:
                clean_l = re.sub(r'^[•\-\*]\s*', '', line).strip()
                if len(clean_l) > 5 and not clean_l.lower().startswith(('developed', 'implemented', 'designed', 'built', 'created', 'integrated')):
                    if len(clean_l.split()) <= 10:
                        if current_proj:
                            extracted_projects.append(current_proj)
                        current_proj = {'title': clean_l, 'details': []}
                    elif current_proj:
                        current_proj['details'].append(clean_l)
                elif current_proj:
                    current_proj['details'].append(clean_l)
            if current_proj:
                extracted_projects.append(current_proj)

        # 4. Professional Summary
        summary_text = ""
        sum_match = re.search(r'(?:summary|profile|about\s+me)\s*\n([\s\S]{30,450}?)(?=\n[A-Z\s]{4,}|\Z)', text, flags=re.IGNORECASE)
        if sum_match:
            summary_text = sum_match.group(1).strip().replace('\n', ' ')

        return {
            'tech_stack': tech_stack,
            'domains': domains,
            'primary_domain': primary_domain,
            'summary_text': summary_text,
            'extracted_projects': extracted_projects[:4],
            'total_skills_detected': len(skills),
        }

    @classmethod
    def analyze_resume(cls, resume_obj) -> Tuple[List[Dict[str, Any]], Dict[str, Any]]:
        """
        Full analysis pipeline on a Resume model instance:
        - Extracts text cleanly
        - Extracts comprehensive technical skills
        - Extracts structured tech stack and technical knowledge domains
        - Calculates ATS score & actionable suggestions
        - Updates resume_obj fields
        """
        if not resume_obj.file:
            return [], {}

        file_path = resume_obj.file.path
        text = cls.extract_text(file_path)
        skills = cls.extract_skills_from_text(text)
        analysis = cls.evaluate_ats_score(text, skills)
        tech_knowledge = cls.extract_tech_knowledge(text, skills)

        analysis['tech_stack'] = tech_knowledge['tech_stack']
        analysis['tech_knowledge'] = tech_knowledge

        resume_obj.extracted_text = text
        resume_obj.extracted_skills = skills
        resume_obj.skills_count = len(skills)
        resume_obj.ats_score = analysis.get('ats_score', 0)
        resume_obj.analysis_summary = analysis
        resume_obj.parsed_at = timezone.now()
        resume_obj.save(update_fields=[
            'extracted_text', 'extracted_skills', 'skills_count', 
            'ats_score', 'analysis_summary', 'parsed_at'
        ])

        return skills, analysis

    @classmethod
    @transaction.atomic
    def sync_skills_to_student_profile(cls, student_profile, extracted_skills: List[Dict[str, Any]], clear_existing: bool = False, tech_knowledge: Optional[Dict[str, Any]] = None) -> int:
        """
        Synchronizes extracted resume skills directly into the StudentProfile.
        Also enriches preferred roles and summary if not set.
        """
        from students.models import Skill, StudentSkill

        if clear_existing:
            student_profile.studentskill_set.all().delete()

        synced_count = 0
        for item in extracted_skills:
            skill_name = item['name']
            category = item.get('category', Skill.Category.PROGRAMMING)
            proficiency = item.get('proficiency', StudentSkill.Proficiency.INTERMEDIATE)

            skill, _ = Skill.objects.get_or_create(
                name=skill_name,
                defaults={'category': category}
            )

            # Update or create student's skill record
            StudentSkill.objects.update_or_create(
                student=student_profile,
                skill=skill,
                defaults={'proficiency': proficiency}
            )
            synced_count += 1

        # Optionally auto-enrich preferred_roles or bio if blank
        updated_profile_fields = []
        if tech_knowledge:
            domains = tech_knowledge.get('domains', [])
            if not student_profile.preferred_roles and domains:
                top_roles = [d['title'] for d in domains[:3]]
                student_profile.preferred_roles = ", ".join(top_roles)
                updated_profile_fields.append('preferred_roles')

            summary = tech_knowledge.get('summary_text', '')
            if not student_profile.bio and summary:
                student_profile.bio = summary[:500]
                updated_profile_fields.append('bio')

        if updated_profile_fields:
            student_profile.save(update_fields=updated_profile_fields)

        return synced_count
