"""
Job Scraper - Fetches real job listings from multiple sources
"""

from typing import List, Dict
from bs4 import BeautifulSoup
import requests
import json



class JobScraper:
    def __init__(self):
        self.user_agent = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
        self.jobs = []
        
    def scrape_remotive(self, limit: int = 20) -> List[Dict]:
        """
        Scrape jobs from jobsites using their public RSS feed       
        """
        jobs = []
        
        try:
            #Remotive's public RSS feed for developer jobs
            rss_url = "https://remotive.com/api/remote-jobs"
            
            response = requests.get(
                rss_url,
                headers={"User-Agent": self.user_agent},
                timeout=10
            )
            
            if response.status_code == 200:
                data = response.json()
                
                #Remotive API returns jobs as an array.
                for job in data.get('jobs', [])[:limit]:
                    jobs.append({
                        'title': job.get('title', ''),
                        'description': self._clean_description(job.get('description', '')),
                        'category': job.get('category', ''),
                        'company_name': job.get('company_name', ''),
                        'url': job.get('url', ''),
                        'publication_date': job.get('publication_date', ''),
                        'tags': job.get('tags', []),
                        'source': 'Remotive'
                    })
                    
                print(f"Scraped {len(jobs)} jobs from Remotive API")
            else:
                print(f"Remotive API returned status {response.status_code}")
                
        except Exception as e:
            print(f"Error scraping Remotive: {e}")
            
        return jobs
        
    def scrape_github_jobs(self, limit: int = 20) -> List[Dict]:
        """       
        Use GitHub's API for repository issues with job tags
        """
        jobs = []
        
        try:
            # Use GitHub's API to search for job postings in issues            
            github_api = "https://api.github.com/search/issues"
            params = {
                'q': 'label:"job" OR label:"hiring" OR label:"career" in:title',
                'sort': 'updated',
                'order': 'desc',
                'per_page': limit
            }
            
            response = requests.get(
                github_api,
                params=params,
                headers={"User-Agent": self.user_agent},
                timeout=10
            )
            
            if response.status_code == 200:
                data = response.json()
                
                for item in data.get('items', []):
                    #Clean up GitHub issue data to look like a job
                    title = item.get('title', '')
                    body = item.get('body', '')
                    
                    if any(keyword in title.lower() for keyword in 
                          ['hiring', 'job', 'career', 'opportunity']):
                        
                        jobs.append({
                            'title': title,
                            'description': self._clean_description(body[:1000]),
                            'category': self._categorize_job(title + ' ' + body),
                            'company_name': self._extract_company_from_github(item.get('repository', {}).get('name', '')),
                            'url': item.get('html_url', ''),
                            'publication_date': item.get('created_at', ''),
                            'tags': self._extract_tags(body),
                            'source': 'GitHub Jobs'
                        })
                        
                print(f"✅ Scraped {len(jobs)} jobs from GitHub")
            else:
                print(f"⚠️ GitHub API returned status {response.status_code}")
                
        except Exception as e:
            print(f"❌ Error scraping GitHub: {e}")
            
        return jobs

    
    def generate_sample_jobs_for_demo(self) -> List[Dict]:
        """
        Generate realistic sample jobs for demo purposes        
        """
        return [
            {
                'title': 'Entry Level Software Engineer',
                'description': 'We are looking for a passionate software engineer to join our team. Requirements: Python programming, database management with PostgreSQL, version control with Git, and basic understanding of cloud services (AWS). Strong problem-solving skills and ability to work in a team environment. Experience with Flask or Django is a plus.',
                'category': 'Software Development',
                'company_name': 'TechCorp Solutions',
                'source': 'Sample Data',
                'tags': ['Python', 'PostgreSQL', 'AWS', 'Git']
            },
            {
                'title': 'Junior Data Analyst',
                'description': 'Seeking a data analyst to help derive insights from our data. Required skills: SQL, Python (Pandas, NumPy), data visualization with Tableau or Plotly, and statistical analysis. Must have excellent communication skills and attention to detail. Knowledge of machine learning basics is a plus.',
                'category': 'Data Science',
                'company_name': 'Data Insights Inc',
                'source': 'Sample Data',
                'tags': ['SQL', 'Python', 'Pandas', 'Tableau']
            },
            {
                'title': 'Frontend Developer Intern',
                'description': 'Looking for a frontend developer intern. Required: JavaScript, React.js, HTML/CSS, responsive design principles. Experience with state management (Redux) and API integration. Must be creative and detail-oriented with strong collaboration skills.',
                'category': 'Frontend Development',
                'company_name': 'Creative Web Studio',
                'source': 'Sample Data',
                'tags': ['JavaScript', 'React', 'HTML/CSS', 'Redux']
            },
            {
                'title': 'DevOps Engineer - Entry Level',
                'description': 'Join our infrastructure team! Requirements: Linux administration, Docker containerization, CI/CD pipelines (Jenkins/GitHub Actions), cloud platforms (AWS/Azure), and scripting with Python or Bash. Strong troubleshooting skills and security awareness required.',
                'category': 'DevOps',
                'company_name': 'CloudNative Systems',
                'source': 'Sample Data',
                'tags': ['Docker', 'AWS', 'CI/CD', 'Linux', 'Python']
            },
            {
                'title': 'Machine Learning Engineer Intern',
                'description': 'We are hiring ML engineers to work on cutting-edge AI solutions. Required: Python, TensorFlow/PyTorch, scikit-learn, data preprocessing, model evaluation. Strong mathematical background in linear algebra and statistics. Experience with computer vision or NLP is highly desirable.',
                'category': 'Machine Learning',
                'company_name': 'AI Innovations Lab',
                'source': 'Sample Data',
                'tags': ['Python', 'TensorFlow', 'PyTorch', 'Machine Learning']
            },
            {
                'title': 'Backend Developer - Junior',
                'description': 'Looking for a backend developer to build scalable APIs. Required: Node.js or Python, RESTful API design, database management (MongoDB/PostgreSQL), and understanding of microservices architecture. Experience with Docker and cloud platforms is a plus.',
                'category': 'Backend Development',
                'company_name': 'API First Corp',
                'source': 'Sample Data',
                'tags': ['Node.js', 'Python', 'REST APIs', 'MongoDB', 'PostgreSQL']
            },
            {
                'title': 'Full Stack Developer Intern',
                'description': 'Join our team as a full stack developer intern! Required: JavaScript, React, Node.js, Express, MongoDB. You will work on real projects with our engineering team. Must be eager to learn and have strong problem-solving skills.',
                'category': 'Full Stack',
                'company_name': 'StartUp Hub',
                'source': 'Sample Data',
                'tags': ['JavaScript', 'React', 'Node.js', 'MongoDB', 'Express']
            },
            {
                'title': 'Cybersecurity Analyst - Entry Level',
                'description': 'Seeking a cybersecurity analyst to help protect our systems. Requirements: Network security fundamentals, vulnerability assessment, SIEM tools, and security best practices. Knowledge of Python for security automation is a plus. Strong analytical skills required.',
                'category': 'Cybersecurity',
                'company_name': 'SecureNet Solutions',
                'source': 'Sample Data',
                'tags': ['Network Security', 'SIEM', 'Vulnerability Assessment', 'Python']
            }
        ]
    

    def scrape_all_sources(self, use_real_scraping: bool = True) -> List[Dict]:
        """
        Main method to scrape jobs from all available sources
        Falls back to sample data if real scraping fails
        """

        all_jobs = []
        
        if use_real_scraping:
            remotive_jobs = self.scrape_remotive(limit=30)
            all_jobs.extend(remotive_jobs)
                                
            #Try GitHub as secondary source
            if len(all_jobs) < 10:
                github_jobs = self.scrape_github_jobs(limit=10)
                all_jobs.extend(github_jobs)
            
            #Add sample jobs to reach minimum count if needed
            if len(all_jobs) < 5:
                print("Not enough jobs scraped, adding sample data...")
                sample_jobs = self.generate_sample_jobs_for_demo()
                all_jobs.extend(sample_jobs[:5])
        else:
            #Demo mode this is a fall abck plan. 
            all_jobs = self.generate_sample_jobs_for_demo()
        
        #Remove duplicates based on title + company
        unique_jobs = []
        seen = set()
        
        for job in all_jobs:
            key = f"{job['title']}_{job.get('company_name', '')}"
            if key not in seen:
                seen.add(key)
                unique_jobs.append(job)
        
        print(f"Total unique jobs collected: {len(unique_jobs)}")
        return unique_jobs
    

    def save_jobs_to_file(self, jobs: List[Dict], filename: str = "data/jobs.json"):
        """Save scraped jobs to JSON file for caching"""
        import os
              
        os.makedirs("data", exist_ok=True)
        
        with open(filename, 'w') as f:
            json.dump({"job_descriptions": jobs}, f, indent=2)
        
        print(f"Saved {len(jobs)} jobs to {filename}")
    

    def load_jobs_from_file(self, filename: str = "data/jobs.json") -> List[Dict]:
        """Load cached jobs from file"""
        try:
            with open(filename, 'r') as f:
                data = json.load(f)
                return data.get('job_descriptions', [])
        except FileNotFoundError:
            return []
    

    #Helper methods
    def _clean_description(self, text: str) -> str:
      
        if not text:
            return ""
        
        # Remove HTML tags
        text = BeautifulSoup(text, 'html.parser').get_text()
        # Remove extra whitespace
        text = ' '.join(text.split())
        return text[:1500]  
    
    def _categorize_job(self, text: str) -> str:
        """Categorize job based on keywords"""
        text_lower = text.lower()
        
        categories = {
            'Frontend': ['react', 'angular', 'vue', 'frontend', 'front-end', 'ui', 'html', 'css'],
            'Backend': ['backend', 'back-end', 'api', 'node.js', 'django', 'flask', 'spring'],
            'Full Stack': ['full stack', 'fullstack', 'full-stack'],
            'Data Science': ['data science', 'data analyst', 'machine learning', 'ai', 'tensorflow'],
            'DevOps': ['devops', 'kubernetes', 'docker', 'ci/cd', 'aws', 'cloud'],
            'Cybersecurity': ['security', 'cybersecurity', 'penetration', 'vulnerability'],
            'Mobile': ['ios', 'android', 'mobile', 'react native', 'flutter']
        }
        
        for category, keywords in categories.items():
            if any(keyword in text_lower for keyword in keywords):
                return category
        
        return 'Software Development'
    
    def _extract_company_from_github(self, repo_name: str) -> str:
        """Extract company name from GitHub repo name"""
        if repo_name:
            parts = repo_name.replace('-', ' ').split()
            if parts:
                return parts[0].title()
        return "Open Source Project"
    

    def _extract_tags(self, text: str) -> List[str]:
        """Extract relevant tags from job description"""
        common_skills = [
            'python', 'java', 'javascript', 'react', 'angular', 'vue',
            'node.js', 'django', 'flask', 'sql', 'mongodb', 'aws',
            'docker', 'kubernetes', 'machine learning', 'ai', 'git'
        ]
        
        text_lower = text.lower()
        tags = [skill for skill in common_skills if skill in text_lower]
        
        return tags[:5]  


if __name__ == "__main__":
    print("Starting job scraper test...")
    
    scraper = JobScraper()
    jobs = scraper.scrape_all_sources(use_real_scraping=True)
    
    print(f"\nFound {len(jobs)} jobs:")
    for i, job in enumerate(jobs[:5], 1):
        print(f"\n{i}. {job['title']} - {job.get('company_name', 'Unknown')}")
        print(f"   Category: {job.get('category', 'N/A')}")
        print(f"   Source: {job.get('source', 'N/A')}")
    
    #Save to file for use in main app
    scraper.save_jobs_to_file(jobs)