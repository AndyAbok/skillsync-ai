"""
Job Matcher - Using Cosine Similarity and Skill Matching
"""

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from typing import List, Dict
from collections import Counter
import numpy as np
import json



class JobMatcher:
    def __init__(self, jobs_data_path: str = "data/sample_jobs.json"):
        with open(jobs_data_path, 'r') as f:
            self.jobs_data = json.load(f)
        
        self.job_descriptions = self.jobs_data.get('job_descriptions', [])
        self.vectorizer = TfidfVectorizer(
            max_features=500,
            stop_words='english',
            ngram_range=(1, 2)
        )
        
        #Preprocess job descriptions
        self.job_texts = [job['description'] for job in self.job_descriptions]
        self.job_titles = [job['title'] for job in self.job_descriptions]
        
        #Create TF-IDF matrix for all jobs
        if self.job_texts:
            self.tfidf_matrix = self.vectorizer.fit_transform(self.job_texts)
    
    def find_matching_jobs(self, user_skills: Dict[str, List[str]], top_n: int = 5) -> List[Dict]:
        """Find jobs matching user's skills"""
                
        user_profile = self._create_user_profile(user_skills)                
        user_vector = self.vectorizer.transform([user_profile])
        
        #Calculate similarity with all jobs and get top mathces.
        similarities = cosine_similarity(user_vector, self.tfidf_matrix)[0]        
        top_indices = similarities.argsort()[-top_n:][::-1]
        
        matches = []
        for idx in top_indices:
            if similarities[idx] > 0:
                job = self.job_descriptions[idx]
                
                #detailed match percentage
                match_percentage = self._calculate_match_percentage(
                    user_skills, 
                    job['description']
                )
                
                matches.append({
                    'title': job['title'],
                    'description': job['description'][:200] + "...",
                    'similarity_score': float(similarities[idx]),
                    'match_percentage': match_percentage
                })
        
        return matches
    
    def _create_user_profile(self, user_skills: Dict[str, List[str]]) -> str:
        """Create a text profile from user's skills"""
        
        profile_parts = []
        
        if user_skills.get('hard_skills'):
            profile_parts.append("Technical skills: " + ", ".join(user_skills['hard_skills']))
        
        if user_skills.get('tools'):
            profile_parts.append("Technologies: " + ", ".join(user_skills['tools']))
        
        if user_skills.get('soft_skills'):
            profile_parts.append("Soft skills: " + ", ".join(user_skills['soft_skills']))
        
        return " ".join(profile_parts)
    

    def _calculate_match_percentage(self, user_skills: Dict[str, List[str]], job_text: str) -> int:
        """Calculate match percentage based on skill overlap"""
        
        job_text_lower = job_text.lower()
        
        all_user_skills = set(
            [s.lower() for s in user_skills.get('hard_skills', [])] +
            [s.lower() for s in user_skills.get('tools', [])]
        )
        
        #Extract skills mentioned in job
        job_skills = set()
        for skill in all_user_skills:
            if skill in job_text_lower:
                job_skills.add(skill)
        
        if not all_user_skills:
            return 0
        
        match_percentage = int((len(job_skills) / len(all_user_skills)) * 100)
        return min(100, match_percentage)
    

    def get_market_trends(self) -> Dict:
        """Analyze job market trends"""
        
        all_skills = Counter()
        
        for job in self.job_descriptions:
            text = job['description'].lower()
            
            #tech keywords
            keywords = ['python', 'java', 'javascript', 'react', 'sql', 
                       'aws', 'docker', 'machine learning', 'data analysis']
            
            for keyword in keywords:
                if keyword in text:
                    all_skills[keyword] += 1
        
        top_skills = [skill for skill, count in all_skills.most_common(10)]
        
        return {
            'top_skills': top_skills,
            'total_jobs': len(self.job_descriptions),
            'trending_skills': top_skills[:5]
        }
    
    def calculate_skill_gaps(self, user_skills: Dict[str, List[str]], market_trends: Dict) -> List[str]:
        """Identify skill gaps based on market trends"""
        
        user_skill_set = set(
            [s.lower() for s in user_skills.get('hard_skills', [])] +
            [s.lower() for s in user_skills.get('tools', [])]
        )
        
        gaps = []
        for skill in market_trends.get('top_skills', []):
            if skill not in user_skill_set:
                gaps.append(skill.title())
        
        return gaps[:5]