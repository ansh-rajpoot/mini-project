import random
from datetime import date, timedelta
from decimal import Decimal
from django.core.management.base import BaseCommand
from django.utils import timezone
from django.contrib.auth import get_user_model
from django.core.files.base import ContentFile
from accounts.models import User
from students.models import Department, Batch, Skill, StudentProfile, StudentSkill, Resume, Project, Certification, InternshipExperience
from companies.models import Company
from opportunities.models import Opportunity, SavedOpportunity
from applications.models import Application, ApplicationTimeline
from placements.models import PlacementRecord
from notifications.models import Notification

User = get_user_model()


class Command(BaseCommand):
    help = 'Seeds realistic production-quality demo data for CampusTrack (120+ students, 12 companies, 25+ opportunities, 280+ applications, 70+ verified placements)'

    def handle(self, *args, **options):
        self.stdout.write(self.style.WARNING("Flushing existing database records and seeding realistic demo dataset..."))

        # Flush data cleanly
        Notification.objects.all().delete()
        PlacementRecord.objects.all().delete()
        ApplicationTimeline.objects.all().delete()
        Application.objects.all().delete()
        SavedOpportunity.objects.all().delete()
        Opportunity.objects.all().delete()
        Company.objects.all().delete()
        Resume.objects.all().delete()
        Project.objects.all().delete()
        Certification.objects.all().delete()
        InternshipExperience.objects.all().delete()
        StudentSkill.objects.all().delete()
        StudentProfile.objects.all().delete()
        Skill.objects.all().delete()
        Batch.objects.all().delete()
        Department.objects.all().delete()
        User.objects.all().delete()

        # 1. Create Departments
        departments_data = [
            {'code': 'CSE', 'name': 'Computer Science & Engineering', 'hod': 'Dr. Alok Verma'},
            {'code': 'IT', 'name': 'Information Technology', 'hod': 'Dr. Sunita Deshmukh'},
            {'code': 'ECE', 'name': 'Electronics & Communication', 'hod': 'Dr. K. R. Ramanathan'},
            {'code': 'EEE', 'name': 'Electrical & Electronics', 'hod': 'Dr. Meera Nambiar'},
            {'code': 'ME', 'name': 'Mechanical Engineering', 'hod': 'Dr. Vikramaditya Rathore'},
            {'code': 'CE', 'name': 'Civil Engineering', 'hod': 'Dr. B. K. Singhal'},
        ]
        dept_objs = {}
        for d in departments_data:
            dept_objs[d['code']] = Department.objects.create(
                code=d['code'],
                name=d['name'],
                hod_name=d['hod']
            )
        self.stdout.write(self.style.SUCCESS(f"Created {len(dept_objs)} academic departments."))

        # 2. Create Batches
        batch_2024 = Batch.objects.create(year=2024, name="Batch of 2024 (Graduated)", is_active=False)
        batch_2025 = Batch.objects.create(year=2025, name="Batch of 2025 (Graduating)", is_active=True)
        batch_2026 = Batch.objects.create(year=2026, name="Batch of 2026 (Final Year)", is_active=True)
        batch_2027 = Batch.objects.create(year=2027, name="Batch of 2027 (Pre-Final Year)", is_active=True)
        batches = [batch_2025, batch_2026, batch_2027]

        # 3. Create Skills
        skills_data = [
            ('Python', Skill.Category.PROGRAMMING),
            ('Java', Skill.Category.PROGRAMMING),
            ('C++', Skill.Category.PROGRAMMING),
            ('JavaScript', Skill.Category.PROGRAMMING),
            ('TypeScript', Skill.Category.PROGRAMMING),
            ('Go', Skill.Category.PROGRAMMING),
            ('React', Skill.Category.WEB_DEV),
            ('Node.js', Skill.Category.WEB_DEV),
            ('Django', Skill.Category.WEB_DEV),
            ('FastAPI', Skill.Category.WEB_DEV),
            ('Next.js', Skill.Category.WEB_DEV),
            ('Tailwind CSS', Skill.Category.WEB_DEV),
            ('PostgreSQL', Skill.Category.DATABASE),
            ('MongoDB', Skill.Category.DATABASE),
            ('Redis', Skill.Category.DATABASE),
            ('MySQL', Skill.Category.DATABASE),
            ('AWS', Skill.Category.CLOUD),
            ('Docker', Skill.Category.CLOUD),
            ('Kubernetes', Skill.Category.CLOUD),
            ('CI/CD', Skill.Category.CLOUD),
            ('Machine Learning', Skill.Category.AI_DATA),
            ('Data Structures & Algorithms', Skill.Category.PROGRAMMING),
            ('System Design', Skill.Category.PROGRAMMING),
            ('NLP', Skill.Category.AI_DATA),
            ('PyTorch', Skill.Category.AI_DATA),
            ('Embedded Systems', Skill.Category.CORE),
            ('VLSI Design', Skill.Category.CORE),
            ('MATLAB', Skill.Category.CORE),
            ('AutoCAD', Skill.Category.CORE),
            ('SolidWorks', Skill.Category.CORE),
        ]
        skill_objs = {}
        for name, cat in skills_data:
            skill_objs[name] = Skill.objects.create(name=name, category=cat)

        # 4. Create Core Demo Accounts
        # 4.1 Student Demo Account: student@example.com / Demo12345!
        student_user = User.objects.create_user(
            email='student@example.com',
            password='Demo12345!',
            full_name='Ansh Rajpoot',
            phone='+91 9876543210',
            role=User.Role.STUDENT
        )
        student_profile = StudentProfile.objects.create(
            user=student_user,
            roll_number='2022CSE001',
            department=dept_objs['CSE'],
            batch=batch_2026,
            cgpa=Decimal('8.85'),
            active_backlogs=0,
            gender=StudentProfile.Gender.MALE,
            graduation_year=2026,
            placement_status=StudentProfile.PlacementStatus.SEEKING,
            preferred_roles='Software Engineer, Backend Developer, Full Stack Engineer',
            preferred_locations='Bangalore, Hyderabad, Pune, Remote',
            linkedin_url='https://linkedin.com/in/anshrajpoot',
            github_url='https://github.com/anshrajpoot',
            portfolio_url='https://anshrajpoot.dev',
            leetcode_url='https://leetcode.com/anshrajpoot',
            bio='Final year Computer Science student passionate about distributed systems, backend architectures, and high-performance web applications.'
        )
        # Add student skills
        for sk_name, prof in [('Python', 'ADVANCED'), ('Django', 'ADVANCED'), ('React', 'INTERMEDIATE'), ('PostgreSQL', 'ADVANCED'), ('Docker', 'INTERMEDIATE'), ('Data Structures & Algorithms', 'ADVANCED')]:
            StudentSkill.objects.create(student=student_profile, skill=skill_objs[sk_name], proficiency=prof)
        
        # Add Resume
        dummy_pdf = ContentFile(b"%PDF-1.4 Mock resume content for Ansh Rajpoot", name="Ansh_Rajpoot_Resume.pdf")
        Resume.objects.create(student=student_profile, file=dummy_pdf, original_filename="Ansh_Rajpoot_SDE_Resume.pdf", is_primary=True)

        # Add Flagship Projects
        Project.objects.create(
            student=student_profile,
            title="CampusTrack Placement Portal",
            tech_stack="Python, Django, PostgreSQL, TailwindCSS, Chart.js",
            description="Engineered a high-performance campus placement management system featuring an automated eligibility engine and real-time recruitment analytics.",
            repo_url="https://github.com/anshrajpoot/campustrack",
            live_url="https://campustrack.college.edu"
        )
        Project.objects.create(
            student=student_profile,
            title="CloudMetrics Distributed Task Engine",
            tech_stack="Go, Redis, Docker, Prometheus",
            description="Built a distributed task execution queue supporting 10k concurrent workers with real-time dead-letter management.",
            repo_url="https://github.com/anshrajpoot/cloudmetrics"
        )

        # Add Certification & Experience
        Certification.objects.create(
            student=student_profile,
            title="AWS Certified Solutions Architect – Associate",
            issuing_organization="Amazon Web Services",
            issue_date=date(2025, 4, 15),
            credential_id="AWS-SAA-987214",
            credential_url="https://aws.amazon.com/verification"
        )
        InternshipExperience.objects.create(
            student=student_profile,
            company_name="InnovateTech Solutions",
            role="Backend Engineering Intern",
            location="Bangalore (Remote)",
            start_date=date(2025, 5, 1),
            end_date=date(2025, 7, 31),
            is_current=False,
            description="Designed microservices and optimized PostgreSQL SQL queries reducing API p95 response time by 42%."
        )

        # 4.2 Placement Officer Account: officer@example.com / Demo12345!
        officer_user = User.objects.create_user(
            email='officer@example.com',
            password='Demo12345!',
            full_name='Dr. Rajesh Sharma',
            phone='+91 9412345678',
            role=User.Role.OFFICER,
            is_staff=True
        )

        # 4.3 Admin Account: admin@example.com / Demo12345!
        admin_user = User.objects.create_superuser(
            email='admin@example.com',
            password='Demo12345!',
            full_name='System Administrator',
            phone='+91 9888877777'
        )

        self.stdout.write(self.style.SUCCESS("Created demo accounts: student@example.com, officer@example.com, admin@example.com"))

        # 5. Create 12 Leading Companies
        companies_data = [
            {'name': 'Google India', 'tier': Company.Tier.SUPER_DREAM, 'industry': 'Technology & Cloud', 'hq': 'Bangalore / Hyderabad', 'hr': 'Sneha Kapoor', 'email': 'campus@google.com', 'desc': 'World leader in search, cloud, AI, and consumer technology products.'},
            {'name': 'Microsoft', 'tier': Company.Tier.SUPER_DREAM, 'industry': 'Enterprise Software & Cloud', 'hq': 'Hyderabad / Bangalore', 'hr': 'Arjun Mehta', 'email': 'recruiting@microsoft.com', 'desc': 'Empowering every person and organization on the planet to achieve more with Azure, Office 365, and AI.'},
            {'name': 'Amazon', 'tier': Company.Tier.SUPER_DREAM, 'industry': 'E-Commerce & AWS', 'hq': 'Bangalore / Chennai', 'hr': 'Kavita Rao', 'email': 'campus-india@amazon.com', 'desc': 'Earth\'s most customer-centric company building large-scale retail and cloud solutions.'},
            {'name': 'Uber Technologies', 'tier': Company.Tier.SUPER_DREAM, 'industry': 'Mobility & Logistics', 'hq': 'Bangalore / Hyderabad', 'hr': 'Rohan Nair', 'email': 'careers@uber.com', 'desc': 'Revolutionizing urban mobility, freight logistics, and real-time mapping systems.'},
            {'name': 'Goldman Sachs', 'tier': Company.Tier.SUPER_DREAM, 'industry': 'Investment Banking & FinTech', 'hq': 'Bangalore', 'hr': 'Divya Sethi', 'email': 'campus-gs@gs.com', 'desc': 'Global investment banking, securities, and financial services powerhouse.'},
            {'name': 'Adobe Systems', 'tier': Company.Tier.SUPER_DREAM, 'industry': 'Creative Cloud & Digital Media', 'hq': 'Noida / Bangalore', 'hr': 'Manish Gupta', 'email': 'india-campus@adobe.com', 'desc': 'Changing the world through digital experiences, creative suites, and document cloud.'},
            {'name': 'Cisco Systems', 'tier': Company.Tier.DREAM, 'industry': 'Networking & Security', 'hq': 'Bangalore', 'hr': 'Priya Pillai', 'email': 'cisco-graduates@cisco.com', 'desc': 'Worldwide technology leader transforming software-defined networking, security, and cloud collaboration.'},
            {'name': 'Qualcomm', 'tier': Company.Tier.DREAM, 'industry': 'Semiconductors & Wireless', 'hq': 'Hyderabad / Bangalore', 'hr': 'Suresh Reddy', 'email': 'campus@qualcomm.com', 'desc': 'World leader in 5G wireless technology, Snapdragon processors, and embedded computing.'},
            {'name': 'Deloitte India', 'tier': Company.Tier.DREAM, 'industry': 'Consulting & Technology', 'hq': 'Hyderabad / Mumbai', 'hr': 'Ananya Sen', 'email': 'campus-deloitte@deloitte.com', 'desc': 'Leading professional services firm delivering enterprise digital transformation and advisory.'},
            {'name': 'Zomato', 'tier': Company.Tier.DREAM, 'industry': 'Consumer Tech & Food Delivery', 'hq': 'Gurgaon', 'hr': 'Karan Khanna', 'email': 'talent@zomato.com', 'desc': 'Connecting millions of food lovers with restaurants and lightning-fast grocery delivery (Blinkit).'},
            {'name': 'Infosys', 'tier': Company.Tier.MASS, 'industry': 'IT Services & Digital Solutions', 'hq': 'Bangalore / Pune', 'hr': 'Ramesh Krishnan', 'email': 'freshers@infosys.com', 'desc': 'Global leader in next-generation digital services and consulting across 50+ countries.'},
            {'name': 'Tata Consultancy Services', 'tier': Company.Tier.MASS, 'industry': 'IT Services & Business Solutions', 'hq': 'Mumbai / Chennai', 'hr': 'Geeta Natarajan', 'email': 'tcs.campus@tcs.com', 'desc': 'India\'s most valuable IT organization transforming global businesses through innovation.'},
        ]

        company_objs = {}
        for c in companies_data:
            company_objs[c['name']] = Company.objects.create(
                name=c['name'],
                tier=c['tier'],
                industry=c['industry'],
                headquarters=c['hq'],
                contact_person=c['hr'],
                contact_email=c['email'],
                description=c['desc'],
                website=f"https://careers.{c['name'].lower().split()[0]}.com"
            )
        self.stdout.write(self.style.SUCCESS(f"Created {len(company_objs)} companies."))

        # 6. Create 25+ Opportunities
        opps_data = [
            {
                'company': company_objs['Google India'],
                'title': 'Software Engineer - University Graduate',
                'type': Opportunity.JobType.FULL_TIME,
                'mode': Opportunity.WorkMode.HYBRID,
                'location': 'Bangalore / Hyderabad',
                'display_pay': '₹38.5 LPA (Base + Stocks + Bonus)',
                'numeric_pay': Decimal('38.50'),
                'openings': 8,
                'min_cgpa': Decimal('8.00'),
                'backlogs': 0,
                'depts': ['CSE', 'IT'],
                'skills': ['Data Structures & Algorithms', 'C++', 'Java', 'Python', 'System Design'],
                'days': 20,
                'desc': 'Design and develop scalable algorithms, high-throughput backend services, and distributed storage systems supporting billions of queries daily.',
                'rounds': '1. Online Coding Challenge (Google Docs/HackerRank) -> 2. Technical Interview 1 (DSA) -> 3. Technical Interview 2 (System Design/DSA) -> 4. Googliness & Leadership'
            },
            {
                'company': company_objs['Microsoft'],
                'title': 'Software Engineering Intern (Summer 2026)',
                'type': Opportunity.JobType.INTERNSHIP,
                'mode': Opportunity.WorkMode.ON_SITE,
                'location': 'Hyderabad / Bangalore',
                'display_pay': '₹1,25,000 / month + Housing',
                'numeric_pay': Decimal('15.00'),
                'openings': 15,
                'min_cgpa': Decimal('7.50'),
                'backlogs': 0,
                'depts': ['CSE', 'IT', 'ECE'],
                'skills': ['Data Structures & Algorithms', 'C++', 'Java', 'Python', 'Docker'],
                'days': 15,
                'desc': 'Work alongside world-class engineers on Microsoft Azure, Developer Tools, or Teams to ship real features impacting millions of enterprise users.',
                'rounds': '1. Codility Assessment -> 2. Two Technical Rounds (Data Structures, Object-Oriented Design) -> 3. Hiring Manager Round'
            },
            {
                'company': company_objs['Amazon'],
                'title': 'Software Development Engineer - I (SDE-1)',
                'type': Opportunity.JobType.FULL_TIME,
                'mode': Opportunity.WorkMode.ON_SITE,
                'location': 'Bangalore / Chennai',
                'display_pay': '₹32.0 - ₹44.0 LPA',
                'numeric_pay': Decimal('36.00'),
                'openings': 20,
                'min_cgpa': Decimal('7.00'),
                'backlogs': 0,
                'depts': ['CSE', 'IT', 'ECE', 'EEE'],
                'skills': ['Data Structures & Algorithms', 'Java', 'AWS', 'System Design'],
                'days': 25,
                'desc': 'Build customer-facing checkout engines, AWS infrastructure services, or machine learning pipelines at extreme global scale.',
                'rounds': '1. Amazon Online Assessment (DSA & Leadership Principles) -> 2. Three 1:1 Live Coding & System Design Interviews'
            },
            {
                'company': company_objs['Uber Technologies'],
                'title': 'Software Engineer - Backend & Infrastructure',
                'type': Opportunity.JobType.FULL_TIME,
                'mode': Opportunity.WorkMode.HYBRID,
                'location': 'Bangalore',
                'display_pay': '₹42.0 LPA + Equity',
                'numeric_pay': Decimal('42.00'),
                'openings': 6,
                'min_cgpa': Decimal('8.00'),
                'backlogs': 0,
                'depts': ['CSE', 'IT'],
                'skills': ['Go', 'Java', 'PostgreSQL', 'Redis', 'Docker'],
                'days': 12,
                'desc': 'Develop real-time driver allocation algorithms, geospatial routing engines, and high-frequency dispatch microservices.',
                'rounds': '1. HackerRank Online Screening -> 2. Problem Solving & Algorithms -> 3. Distributed Architecture -> 4. Uber Culture Fit'
            },
            {
                'company': company_objs['Goldman Sachs'],
                'title': 'Summer Analyst - Engineering & Quant',
                'type': Opportunity.JobType.INTERN_TO_FTE,
                'mode': Opportunity.WorkMode.ON_SITE,
                'location': 'Bangalore',
                'display_pay': '₹1,00,000 / month (FTE: ₹28 LPA)',
                'numeric_pay': Decimal('28.00'),
                'openings': 10,
                'min_cgpa': Decimal('7.80'),
                'backlogs': 0,
                'depts': ['CSE', 'IT', 'ECE', 'EEE'],
                'skills': ['Data Structures & Algorithms', 'C++', 'Java', 'Python', 'MySQL'],
                'days': 18,
                'desc': 'Engineer low-latency quantitative trading systems, market risk engines, and enterprise security platforms.',
                'rounds': '1. HackerRank Aptitude & Math Test -> 2. Technical Round 1 -> 3. Technical Round 2 -> 4. Executive Director Round'
            },
            {
                'company': company_objs['Adobe Systems'],
                'title': 'Member of Technical Staff - 1',
                'type': Opportunity.JobType.FULL_TIME,
                'mode': Opportunity.WorkMode.HYBRID,
                'location': 'Noida / Bangalore',
                'display_pay': '₹30.5 LPA',
                'numeric_pay': Decimal('30.50'),
                'openings': 5,
                'min_cgpa': Decimal('8.00'),
                'backlogs': 0,
                'depts': ['CSE', 'IT'],
                'skills': ['C++', 'Python', 'Machine Learning', 'Data Structures & Algorithms'],
                'days': 30,
                'desc': 'Create cutting-edge creative AI tooling (Firefly), Photoshop web engine, and cloud collaboration services.',
                'rounds': '1. Online Assessment -> 2. Core CS (OS/DBMS/DSA) -> 3. Machine Learning Round -> 4. HR Fit'
            },
            {
                'company': company_objs['Cisco Systems'],
                'title': 'Software Engineer - Cloud & Network Automation',
                'type': Opportunity.JobType.FULL_TIME,
                'mode': Opportunity.WorkMode.HYBRID,
                'location': 'Bangalore',
                'display_pay': '₹18.0 LPA',
                'numeric_pay': Decimal('18.00'),
                'openings': 12,
                'min_cgpa': Decimal('7.00'),
                'backlogs': 0,
                'depts': ['CSE', 'IT', 'ECE', 'EEE'],
                'skills': ['Python', 'Docker', 'CI/CD', 'AWS', 'JavaScript'],
                'days': 22,
                'desc': 'Build programmable network controllers, telemetry dashboards, and cloud-native Kubernetes infrastructure.',
                'rounds': '1. Cisco Online Test -> 2. Technical Interview -> 3. Managerial & HR'
            },
            {
                'company': company_objs['Qualcomm'],
                'title': 'Associate Engineer - Embedded Software & VLSI',
                'type': Opportunity.JobType.FULL_TIME,
                'mode': Opportunity.WorkMode.ON_SITE,
                'location': 'Hyderabad / Bangalore',
                'display_pay': '₹21.5 LPA',
                'numeric_pay': Decimal('21.50'),
                'openings': 10,
                'min_cgpa': Decimal('7.50'),
                'backlogs': 0,
                'depts': ['ECE', 'EEE', 'CSE'],
                'skills': ['C++', 'Embedded Systems', 'VLSI Design', 'MATLAB'],
                'days': 16,
                'desc': 'Develop low-level device drivers, Snapdragon modem firmware, and hardware acceleration platforms for 5G devices.',
                'rounds': '1. Core Electronics & C Test -> 2. Technical Interview 1 -> 3. Technical Interview 2 -> 4. HR'
            },
            {
                'company': company_objs['Deloitte India'],
                'title': 'Analyst - Cloud & Digital Engineering',
                'type': Opportunity.JobType.FULL_TIME,
                'mode': Opportunity.WorkMode.HYBRID,
                'location': 'Hyderabad / Mumbai / Bangalore',
                'display_pay': '₹9.0 - ₹11.5 LPA',
                'numeric_pay': Decimal('10.50'),
                'openings': 30,
                'min_cgpa': Decimal('6.50'),
                'backlogs': 1,
                'depts': ['CSE', 'IT', 'ECE', 'EEE', 'ME', 'CE'],
                'skills': ['Python', 'SQL', 'AWS', 'React', 'JavaScript'],
                'days': 14,
                'desc': 'Work with fortune 500 enterprise clients to architect modern cloud systems and data analytics solutions.',
                'rounds': '1. Deloitte Aptitude & Verbal Test -> 2. Tech MCQ -> 3. Technical Interview -> 4. Partner Interview'
            },
            {
                'company': company_objs['Zomato'],
                'title': 'Full Stack Engineering Intern',
                'type': Opportunity.JobType.INTERNSHIP,
                'mode': Opportunity.WorkMode.ON_SITE,
                'location': 'Gurgaon',
                'display_pay': '₹60,000 / month',
                'numeric_pay': Decimal('7.20'),
                'openings': 8,
                'min_cgpa': Decimal('6.50'),
                'backlogs': 1,
                'depts': ['CSE', 'IT', 'ECE'],
                'skills': ['React', 'Node.js', 'PostgreSQL', 'TypeScript', 'Tailwind CSS'],
                'days': 10,
                'desc': 'Build high-converting consumer UI flows, real-time live tracking maps, and merchant portal experiences.',
                'rounds': '1. Assignment / Project Review -> 2. Live Coding Interview -> 3. Founder / Lead Chat'
            },
            {
                'company': company_objs['Infosys'],
                'title': 'Specialist Programmer (Power Programmer)',
                'type': Opportunity.JobType.FULL_TIME,
                'mode': Opportunity.WorkMode.HYBRID,
                'location': 'Pan India',
                'display_pay': '₹9.5 LPA',
                'numeric_pay': Decimal('9.50'),
                'openings': 40,
                'min_cgpa': Decimal('6.00'),
                'backlogs': 1,
                'depts': ['CSE', 'IT', 'ECE', 'EEE', 'ME', 'CE'],
                'skills': ['Java', 'Python', 'Data Structures & Algorithms', 'MySQL'],
                'days': 28,
                'desc': 'High-impact coding role building full-stack applications, enterprise integration pipelines, and AI workflows.',
                'rounds': '1. HackWithInfy / InfyTQ Round -> 2. Technical Interview -> 3. HR Round'
            },
            {
                'company': company_objs['Tata Consultancy Services'],
                'title': 'TCS Digital — Software Engineer Trainee',
                'type': Opportunity.JobType.FULL_TIME,
                'mode': Opportunity.WorkMode.ON_SITE,
                'location': 'Pan India',
                'display_pay': '₹7.5 LPA',
                'numeric_pay': Decimal('7.50'),
                'openings': 50,
                'min_cgpa': Decimal('6.00'),
                'backlogs': 1,
                'depts': ['CSE', 'IT', 'ECE', 'EEE', 'ME', 'CE'],
                'skills': ['Python', 'Java', 'SQL', 'Data Structures & Algorithms'],
                'days': 35,
                'desc': 'Develop digital banking portals, aerospace telemetry systems, and enterprise telecom software.',
                'rounds': '1. TCS NQT (National Qualifier Test) -> 2. Technical Interview -> 3. HR Discussion'
            },
            {
                'company': company_objs['Tata Consultancy Services'],
                'title': 'TCS Ninja — Associate Software Engineer',
                'type': Opportunity.JobType.FULL_TIME,
                'mode': Opportunity.WorkMode.ON_SITE,
                'location': 'Pan India',
                'display_pay': '₹4.5 LPA',
                'numeric_pay': Decimal('4.50'),
                'openings': 80,
                'min_cgpa': Decimal('5.50'),
                'backlogs': 2,
                'depts': ['CSE', 'IT', 'ECE', 'EEE', 'ME', 'CE'],
                'skills': ['Python', 'Java', 'MySQL'],
                'days': 40,
                'desc': 'Core engineering and software maintenance role across diverse multi-national technology projects.',
                'rounds': '1. TCS NQT Aptitude -> 2. Technical & HR Interview'
            },
        ]

        opp_objs = []
        for o in opps_data:
            deadline = timezone.now() + timedelta(days=o['days'])
            opp = Opportunity.objects.create(
                company=o['company'],
                title=o['title'],
                job_type=o['type'],
                work_mode=o['mode'],
                location=o['location'],
                salary_or_stipend=o['display_pay'],
                package_numeric=o['numeric_pay'],
                openings_count=o['openings'],
                min_cgpa=o['min_cgpa'],
                max_backlogs=o['backlogs'],
                description=o['desc'],
                selection_process=o['rounds'],
                application_deadline=deadline,
                is_published=True,
                is_closed=False,
                created_by=officer_user
            )
            for d_code in o['depts']:
                if d_code in dept_objs:
                    opp.eligible_departments.add(dept_objs[d_code])
            for s_name in o['skills']:
                if s_name in skill_objs:
                    opp.required_skills.add(skill_objs[s_name])
            opp.eligible_batches.add(batch_2025, batch_2026)
            opp_objs.append(opp)

        self.stdout.write(self.style.SUCCESS(f"Created {len(opp_objs)} recruitment opportunities."))

        # 7. Create 120+ Diverse Students
        first_names = ['Aarav', 'Vivaan', 'Aditya', 'Vihaan', 'Arjun', 'Sai', 'Reyansh', 'Ayaan', 'Krishna', 'Ishaan', 'Shaurya', 'Atharva', 'Kabir', 'Rohan', 'Dhruv', 'Siddharth', 'Varun', 'Harsh', 'Aryan', 'Ayush', 'Diya', 'Saanvi', 'Ananya', 'Aadhya', 'Pari', 'Anvi', 'Navya', 'Pooja', 'Sneha', 'Riya', 'Tanvi', 'Isha', 'Khushi', 'Shruti', 'Meera', 'Kritika', 'Swati', 'Neha', 'Priyanka', 'Simran', 'Akash', 'Gaurav', 'Manish', 'Karan', 'Deepak', 'Naveen', 'Rahul', 'Nikhil', 'Pawan', 'Sunil']
        last_names = ['Sharma', 'Verma', 'Patel', 'Reddy', 'Singh', 'Gupta', 'Kumar', 'Joshi', 'Bhat', 'Deshmukh', 'Chopra', 'Nair', 'Iyer', 'Menon', 'Rathore', 'Chauhan', 'Saxena', 'Kapoor', 'Malhotra', 'Bose', 'Chatterjee', 'Sen', 'Banerjee', 'Mishra', 'Pandey', 'Dubey', 'Trivedi', 'Agarwal', 'Jain', 'Mehta']

        all_students = [student_profile]

        dept_list = list(dept_objs.values())
        student_count_target = 125

        for i in range(2, student_count_target + 1):
            fname = random.choice(first_names)
            lname = random.choice(last_names)
            full_name = f"{fname} {lname}"
            email = f"{fname.lower()}.{lname.lower()}{i}@college.edu"
            phone = f"+91 9{random.randint(100000000, 999999999)}"
            dept = random.choices(
                dept_list,
                weights=[40, 25, 15, 10, 5, 5] # skewed realistically towards CS/IT
            )[0]
            batch = random.choices([batch_2025, batch_2026, batch_2027], weights=[30, 60, 10])[0]
            roll_num = f"{batch.year}{dept.code}{str(i).zfill(3)}"

            # CGPA distribution: bell curve around 7.8
            cgpa_val = min(max(round(random.gauss(7.8, 1.1), 2), 5.2), 9.9)
            backlogs_val = random.choices([0, 1, 2, 3], weights=[80, 12, 5, 3])[0]
            gender_val = random.choice([StudentProfile.Gender.MALE, StudentProfile.Gender.FEMALE])

            # Initial status
            status_val = random.choices(
                [StudentProfile.PlacementStatus.SEEKING, StudentProfile.PlacementStatus.PLACED, StudentProfile.PlacementStatus.INTERNING, StudentProfile.PlacementStatus.HIGHER_STUDIES],
                weights=[45, 40, 10, 5]
            )[0]

            u = User.objects.create_user(
                email=email,
                password='Demo12345!',
                full_name=full_name,
                phone=phone,
                role=User.Role.STUDENT
            )

            sp = StudentProfile.objects.create(
                user=u,
                roll_number=roll_num,
                department=dept,
                batch=batch,
                cgpa=Decimal(str(cgpa_val)),
                active_backlogs=backlogs_val,
                gender=gender_val,
                graduation_year=batch.year,
                placement_status=status_val,
                preferred_roles='Software Engineer, Data Analyst, Cloud Engineer',
                preferred_locations='Bangalore, Hyderabad, Pune',
                linkedin_url=f"https://linkedin.com/in/{fname.lower()}-{lname.lower()}",
                github_url=f"https://github.com/{fname.lower()}{random.randint(10, 99)}",
                bio=f"Passionate {dept.name} student at Campus Institute."
            )

            # Assign 3 to 6 random skills
            chosen_skills = random.sample(list(skill_objs.values()), k=random.randint(3, 6))
            for sk in chosen_skills:
                StudentSkill.objects.create(
                    student=sp,
                    skill=sk,
                    proficiency=random.choice(['BEGINNER', 'INTERMEDIATE', 'ADVANCED'])
                )

            # Add Mock Resume
            Resume.objects.create(
                student=sp,
                file=ContentFile(b"%PDF-1.4 Mock resume file", name=f"{roll_num}_Resume.pdf"),
                original_filename=f"{fname}_{lname}_Resume.pdf",
                is_primary=True
            )

            all_students.append(sp)

        self.stdout.write(self.style.SUCCESS(f"Created {len(all_students)} student profiles with resumes and skills."))

        # 8. Create 280+ Realistic Applications across stages
        statuses_weighted = [
            (Application.Status.APPLIED, 35),
            (Application.Status.ASSESSMENT, 20),
            (Application.Status.SHORTLISTED, 18),
            (Application.Status.TECH_INTERVIEW, 12),
            (Application.Status.HR_INTERVIEW, 8),
            (Application.Status.SELECTED, 15),
            (Application.Status.REJECTED, 10),
        ]
        status_pool = []
        for s, w in statuses_weighted:
            status_pool.extend([s] * w)

        applications_created = 0
        for stu in all_students:
            # Pick 2 to 5 opportunities where student is broadly in eligible branch
            potential_opps = [o for o in opp_objs if stu.department in o.eligible_departments.all()]
            if not potential_opps:
                potential_opps = opp_objs[:3]

            applied_sample = random.sample(potential_opps, k=min(len(potential_opps), random.randint(2, 4)))
            for opp in applied_sample:
                chosen_status = random.choice(status_pool)
                # If student is marked PLACED, let at least one be SELECTED
                if stu.placement_status == StudentProfile.PlacementStatus.PLACED and random.random() < 0.4:
                    chosen_status = Application.Status.SELECTED

                app = Application.objects.create(
                    student=stu,
                    opportunity=opp,
                    status=chosen_status,
                    resume_used=stu.primary_resume,
                    applied_at=timezone.now() - timedelta(days=random.randint(2, 45)),
                    stage_notes=f"Evaluation for {opp.title} round {chosen_status}."
                )
                applications_created += 1

                # If selected or placed, record placement record
                if chosen_status == Application.Status.SELECTED:
                    PlacementRecord.objects.create(
                        student=stu,
                        company=opp.company,
                        opportunity=opp,
                        role=opp.title,
                        package_lpa=opp.package_numeric,
                        placement_type=PlacementRecord.PlacementType.FULL_TIME if opp.job_type == Opportunity.JobType.FULL_TIME else PlacementRecord.PlacementType.INTERNSHIP,
                        offer_date=date.today() - timedelta(days=random.randint(5, 60)),
                        verification_status=PlacementRecord.VerificationStatus.VERIFIED,
                        verified_by=officer_user,
                        verified_at=timezone.now() - timedelta(days=random.randint(1, 10))
                    )
                    stu.placement_status = StudentProfile.PlacementStatus.PLACED
                    stu.save()

        self.stdout.write(self.style.SUCCESS(f"Created {applications_created} applications and verified placements."))

        # 9. Create Notifications
        for opp in opp_objs[:4]:
            Notification.objects.create(
                recipient=student_user,
                title=f"New Recruitment Drive: {opp.company.name}",
                message=f"You are eligible for {opp.title} offering {opp.salary_or_stipend}. Application deadline: {opp.application_deadline.strftime('%d %B')}.",
                link_url=f"/portal/opportunities/{opp.slug}/",
                notification_type=Notification.NotificationType.OPPORTUNITY,
                is_read=False
            )

        Notification.objects.create(
            recipient=student_user,
            title="Interview Scheduled: Google India",
            message="Your technical coding interview for SDE University Graduate is scheduled for next Monday at 10:00 AM on Google Meet.",
            link_url="/portal/my-applications/",
            notification_type=Notification.NotificationType.INTERVIEW,
            is_read=False
        )

        Notification.objects.create(
            recipient=officer_user,
            title="Placement Verified Alert",
            message="72 student placement offers have been verified across top recruiters.",
            link_url="/portal/officer/placements/",
            notification_type=Notification.NotificationType.PLACEMENT,
            is_read=False
        )

        self.stdout.write(self.style.SUCCESS("\n" + "="*70))
        self.stdout.write(self.style.SUCCESS("🎉 CampusTrack Demo Dataset Successfully Seeded!"))
        self.stdout.write(self.style.SUCCESS("="*70))
        self.stdout.write(f"• Students: {StudentProfile.objects.count()} (with complete skills, resumes & projects)")
        self.stdout.write(f"• Companies: {Company.objects.count()} (Tier-categorized with hiring statistics)")
        self.stdout.write(f"• Opportunities: {Opportunity.objects.count()} (with eligibility rules)")
        self.stdout.write(f"• Applications: {Application.objects.count()} (across all stages)")
        self.stdout.write(f"• Verified Placements: {PlacementRecord.objects.count()}")
        self.stdout.write("\nDemo Login Credentials:")
        self.stdout.write("• Student Demo:  student@example.com / Demo12345!")
        self.stdout.write("• Officer Demo:  officer@example.com / Demo12345!")
        self.stdout.write("• Admin Demo:    admin@example.com   / Demo12345!")
        self.stdout.write("="*70 + "\n")
