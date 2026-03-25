"""
SkillSync AI - LLM-Free Career Development Assistant
Uses traditional NLP and ML techniques
"""

import streamlit as st
import pandas as pd
import plotly.express as px
from utils.skill_extractor import SkillExtractor
from utils.job_matcher import JobMatcher
import io
import datetime

try:
    from reportlab.pdfgen import canvas
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.units import inch
except ModuleNotFoundError:  # pragma: no cover
    canvas = None
    A4 = None
    inch = None
#import matplotlib.pyplot as plt

# Page configuration
st.set_page_config(
    page_title="SkillSync AI",
    page_icon="🎯",
    layout="wide"
)

# Custom CSS
st.markdown("""
    <style>
    .main-header {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 2rem;
        border-radius: 10px;
        color: white;
        text-align: center;
        margin-bottom: 2rem;
    }
    .skill-badge {
        background-color: #e0e7ff;
        padding: 0.5rem 1rem;
        border-radius: 20px;
        display: inline-block;
        margin: 0.25rem;
        color: #4c51bf;
        font-size: 0.9rem;
    }
    .gap-badge {
        background-color: #fed7d7;
        color: #c53030;
    }
    .metric-card {
        background-color: #f7fafc;
        padding: 1rem;
        border-radius: 10px;
        text-align: center;
        border: 1px solid #e2e8f0;
    }
    </style>
""", unsafe_allow_html=True)

# Initialize session state
if 'skill_extractor' not in st.session_state:
    st.session_state.skill_extractor = SkillExtractor()

if 'job_matcher' not in st.session_state:
    st.session_state.job_matcher = JobMatcher()

if 'analysis_done' not in st.session_state:
    st.session_state.analysis_done = False

# PDF export
if 'pdf_bytes' not in st.session_state:
    st.session_state.pdf_bytes = None
if 'pdf_file_name' not in st.session_state:
    st.session_state.pdf_file_name = None


def _build_pdf_report_bytes(
    *,
    skills: dict,
    matching_jobs: list,
    skill_gaps: list,
    market_trends: dict,
) -> bytes:
    """Build a simple PDF report (no HTML renderer)."""

    if canvas is None or A4 is None or inch is None:
        raise ModuleNotFoundError(
            "reportlab is required for PDF export. Run `pip install -r requirements.txt`."
        )

    def wrap_text(cnv: canvas.Canvas, text: str, *, font_name: str, font_size: int, max_width: float) -> list[str]:
        words = (text or "").split()
        if not words:
            return [""]

        lines: list[str] = []
        current: list[str] = []
        for w in words:
            candidate = " ".join(current + [w]) if current else w
            if cnv.stringWidth(candidate, font_name, font_size) <= max_width:
                current.append(w)
            else:
                if current:
                    lines.append(" ".join(current))
                current = [w]
        if current:
            lines.append(" ".join(current))
        return lines

    buf = io.BytesIO()
    c = canvas.Canvas(buf, pagesize=A4)
    width, height = A4

    margin_x = 0.75 * inch
    margin_y = 0.75 * inch
    max_width = width - (2 * margin_x)

    line_height = 13
    font_body = "Helvetica"
    font_bold = "Helvetica-Bold"

    def new_page() -> float:
        c.showPage()
        return height - margin_y

    y = height - margin_y

    c.setFont(font_bold, 16)
    c.drawString(margin_x, y, "SkillSync AI - Career Development Report")
    y -= 22

    c.setFont(font_body, 10)
    generated = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")
    c.drawString(margin_x, y, f"Generated: {generated}")
    y -= 18

    def draw_wrapped(text: str, *, font_size: int = 10) -> None:
        nonlocal y
        c.setFont(font_body, font_size)
        for line in wrap_text(c, text, font_name=font_body, font_size=font_size, max_width=max_width):
            if y < margin_y + line_height:
                y = new_page()
                c.setFont(font_body, font_size)
            c.drawString(margin_x, y, line)
            y -= line_height

    def draw_heading(text: str) -> None:
        nonlocal y
        c.setFont(font_bold, 12)
        if y < margin_y + 30:
            y = new_page()
        c.drawString(margin_x, y, text)
        y -= 18

    # Skills
    draw_heading("Your Skills")
    hard = skills.get("hard_skills", []) or []
    tools = skills.get("tools", []) or []
    soft = skills.get("soft_skills", []) or []

    draw_wrapped(f"Hard Skills: {', '.join(hard) if hard else 'None identified'}")
    draw_wrapped(f"Tools & Technologies: {', '.join(tools) if tools else 'None identified'}")
    draw_wrapped(f"Soft Skills: {', '.join(soft) if soft else 'None identified'}")

    # Job matches
    y -= 6
    draw_heading("Top Job Matches")
    if matching_jobs:
        for i, job in enumerate(matching_jobs, 1):
            title = job.get("title", "Untitled Role")
            match_pct = job.get("match_percentage", 0)
            draw_wrapped(f"{i}. {title} (Match: {match_pct}%)", font_size=10)
            draw_wrapped(f"Description: {job.get('description', '')}", font_size=10)
            y -= 6
    else:
        draw_wrapped("No matching jobs found for the provided experience.")

    # Skill gaps
    y -= 6
    draw_heading("Skill Gaps to Address")
    gaps = skill_gaps or []
    if gaps:
        for gap in gaps:
            draw_wrapped(f"- {gap}", font_size=10)
    else:
        draw_wrapped("None detected based on current market demand.")

    # Learning path
    y -= 6
    draw_heading("Recommended Learning Path")
    if gaps:
        for i, gap in enumerate(gaps[:3], 1):
            gap_lower = gap.lower()
            draw_wrapped(f"{i}) {gap}", font_size=10)

            if any(t in gap_lower for t in ["python", "javascript", "java"]):
                draw_wrapped(f"- Take an online course on {gap} fundamentals", font_size=10)
                draw_wrapped(f"- Build a small project using {gap}", font_size=10)
            elif any(t in gap_lower for t in ["aws", "docker", "kubernetes"]):
                draw_wrapped(f"- Get hands-on with {gap} through free tier services", font_size=10)
                draw_wrapped(f"- Complete {gap} certification path", font_size=10)
            elif any(t in gap_lower for t in ["machine learning", "data"]):
                draw_wrapped("- Take Andrew Ng's Machine Learning course", font_size=10)
                draw_wrapped("- Practice with Kaggle competitions", font_size=10)
            else:
                draw_wrapped(f"- Explore {gap} through online tutorials", font_size=10)
                draw_wrapped(f"- Join communities focused on {gap}", font_size=10)
    else:
        draw_wrapped("Add more details to your experience to get tailored gaps and recommendations.")

    # Market trends
    y -= 6
    draw_heading("Market Trends")
    top_skills = (market_trends or {}).get("top_skills", []) or []
    draw_wrapped(f"Top in demand: {', '.join([s.title() for s in top_skills[:10]]) if top_skills else 'N/A'}")

    c.save()
    buf.seek(0)
    return buf.getvalue()

# Header
st.markdown("""
    <div class="main-header">
        <h1>🎯 SkillSync AI</h1>
        <p style="font-size: 1.2rem;">AI-Powered Career Development Assistant</p>
        <p style="font-size: 0.9rem; opacity: 0.9;">Using TF-IDF, Cosine Similarity, and Advanced NLP Techniques</p>
    </div>
""", unsafe_allow_html=True)

# Sidebar
with st.sidebar:
    st.markdown("## 📊 Market Insights")
    
    # Get market trends
    market_trends = st.session_state.job_matcher.get_market_trends()
    
    st.markdown("### Skills in Demand")
    for skill in market_trends['top_skills'][:5]:
        st.markdown(f"- {skill.title()}")
    
    st.markdown(f"---\n*Analyzed {market_trends['total_jobs']} job postings*")
    
    st.markdown("### 🧠 How It Works")
    with st.expander("Technical Details"):
        st.markdown("""
        - **TF-IDF Vectorization**: Converts text to numerical features
        - **Cosine Similarity**: Matches your profile with jobs
        - **Keyword Extraction**: Identifies skills using pattern matching
        - **NLP Techniques**: Lemmatization, tokenization, stopword removal
        - **No External APIs**: 100% free and self-contained
        """)
    
    st.markdown("### Tips for better results")
    st.info("""
    1. **Be detailed** - More details = Better analysis
    2. **Mention technologies** - List frameworks, languages, tools
    3. **Describe outcomes** - What did you achieve?
    4. **Include soft skills** - Leadership, communication, etc.
    """)

# Main content
col1, col2 = st.columns([2, 1])

with col1:
    st.markdown("## 📝 Describe Your Experience")
    
    with st.expander("Example - Copy and try this!"):
        st.markdown("""
        **Full Stack Developer Project:**
        > "I built a full-stack web application using Python and Flask for the backend, 
        > React for the frontend, and PostgreSQL for database management. 
        > I deployed the application on AWS EC2 and implemented CI/CD using GitHub Actions. 
        > The project required strong problem-solving skills and teamwork as I collaborated 
        > with 3 other developers. I also presented the project at the university tech fair."
        """)
    
    user_experience = st.text_area(
        "Your Experience",
        height=200,
        placeholder="Describe your projects, internships, coursework, or hackathon experiences in detail...",
        key="experience_input"
    )
    
    analyze_button = st.button("🚀 Analyze My Profile", type="primary", use_container_width=True)

# Process analysis
if analyze_button and user_experience:
    with st.spinner("🧠 Analyzing your skills using NLP and ML..."):
        # Extract skills
        skills = st.session_state.skill_extractor.extract_skills(user_experience)
        
        # Find matching jobs
        matching_jobs = st.session_state.job_matcher.find_matching_jobs(skills, top_n=5)
        
        # Get market trends
        market_trends = st.session_state.job_matcher.get_market_trends()
        
        # Calculate skill gaps
        skill_gaps = st.session_state.job_matcher.calculate_skill_gaps(skills, market_trends)
        
        # Store in session state
        st.session_state.skills = skills
        st.session_state.matching_jobs = matching_jobs
        st.session_state.skill_gaps = skill_gaps
        st.session_state.market_trends = market_trends
        st.session_state.analysis_done = True

# Display results
if st.session_state.analysis_done:
    st.markdown("---")
    st.markdown("## 📊 Your Personalized Analysis")
    
    # Top metrics
    col_metrics1, col_metrics2, col_metrics3, col_metrics4 = st.columns(4)
    
    with col_metrics1:
        st.markdown('<div class="metric-card">', unsafe_allow_html=True)
        st.metric("Hard Skills", len(st.session_state.skills.get('hard_skills', [])))
        st.markdown('</div>', unsafe_allow_html=True)
    
    with col_metrics2:
        st.markdown('<div class="metric-card">', unsafe_allow_html=True)
        st.metric("Technologies", len(st.session_state.skills.get('tools', [])))
        st.markdown('</div>', unsafe_allow_html=True)
    
    with col_metrics3:
        st.markdown('<div class="metric-card">', unsafe_allow_html=True)
        st.metric("Soft Skills", len(st.session_state.skills.get('soft_skills', [])))
        st.markdown('</div>', unsafe_allow_html=True)
    
    with col_metrics4:
        st.markdown('<div class="metric-card">', unsafe_allow_html=True)
        st.metric("Job Matches", len(st.session_state.matching_jobs))
        st.markdown('</div>', unsafe_allow_html=True)
    
    # Skills section
    st.markdown("### 🔍 Skills Identified")
    
    col_skills1, col_skills2, col_skills3 = st.columns(3)
    
    with col_skills1:
        st.markdown("**💻 Technical Skills**")
        for skill in st.session_state.skills.get('hard_skills', [])[:8]:
            st.markdown(f"- {skill}")
    
    with col_skills2:
        st.markdown("**🛠️ Tools & Technologies**")
        for tool in st.session_state.skills.get('tools', [])[:8]:
            st.markdown(f"- {tool}")
    
    with col_skills3:
        st.markdown("**🤝 Soft Skills**")
        for skill in st.session_state.skills.get('soft_skills', [])[:5]:
            st.markdown(f"- {skill}")
    
    # Job matches
    if st.session_state.matching_jobs:
        st.markdown("### 🎯 Top Job Matches")
        
        for i, job in enumerate(st.session_state.matching_jobs, 1):
            with st.expander(f"{i}. {job['title']} - {job['match_percentage']}% Match"):
                st.markdown(f"**Description:** {job['description']}")
                st.markdown(f"**Match Score:** {job['match_percentage']}%")
                
                # Progress bar for match percentage
                st.progress(job['match_percentage'] / 100)
    
    # Skill gaps and recommendations
    if st.session_state.skill_gaps:
        st.markdown("### ⚠️ Skill Gaps to Address")
        st.markdown("*Based on current market demand, consider developing these skills:*")
        
        gap_html = "".join([f'<span class="skill-badge gap-badge">{gap}</span>' for gap in st.session_state.skill_gaps])
        st.markdown(gap_html, unsafe_allow_html=True)
        
        # Learning recommendations
        st.markdown("### 📚 Recommended Learning Path")
        
        for gap in st.session_state.skill_gaps[:3]:
            st.markdown(f"**🎓 {gap}**")
            
            # Generate recommendations based on skill type
            if any(tech in gap.lower() for tech in ['python', 'javascript', 'java']):
                st.markdown(f"- Take an online course on {gap} fundamentals")
                st.markdown(f"- Build a small project using {gap}")
            elif any(tech in gap.lower() for tech in ['aws', 'docker', 'kubernetes']):
                st.markdown(f"- Get hands-on with {gap} through free tier services")
                st.markdown(f"- Complete {gap} certification path")
            elif any(tech in gap.lower() for tech in ['machine learning', 'data']):
                st.markdown(f"- Take Andrew Ng's Machine Learning course")
                st.markdown(f"- Practice with Kaggle competitions")
            else:
                st.markdown(f"- Explore {gap} through online tutorials")
                st.markdown(f"- Join communities focused on {gap}")
    else:
        st.success("🎉 Excellent! Your skills align well with market demands!")
    
    # Visualization of skill distribution
    st.markdown("### 📈 Skill Distribution")
    
    skill_counts = {
        "Technical Skills": len(st.session_state.skills.get('hard_skills', [])),
        "Technologies": len(st.session_state.skills.get('tools', [])),
        "Soft Skills": len(st.session_state.skills.get('soft_skills', []))
    }
    
    fig = px.bar(
        x=list(skill_counts.keys()),
        y=list(skill_counts.values()),
        title="Your Skill Profile",
        color=list(skill_counts.keys()),
        color_discrete_sequence=['#667eea', '#48bb78', '#ed8936']
    )
    fig.update_layout(showlegend=False, height=400)
    st.plotly_chart(fig, use_container_width=True)
    
    # Market trends visualization
    st.markdown("### 📊 Current Market Trends")
    
    trend_data = pd.DataFrame({
        'Skill': st.session_state.market_trends['top_skills'][:8],
        'Demand': [100 - i*8 for i in range(8)]  # Simulated demand scores
    })
    
    fig2 = px.bar(
        trend_data,
        x='Skill',
        y='Demand',
        title="Top Skills in Job Market",
        color='Demand',
        color_continuous_scale='viridis'
    )
    st.plotly_chart(fig2, use_container_width=True)
    
    # Export options
    st.markdown("---")
    col_btn1, col_btn2, col_btn3 = st.columns(3)
    
    with col_btn1:
        if st.button("📋 Copy Skills", use_container_width=True):
            skills_text = ", ".join(st.session_state.skills.get('hard_skills', []) + 
                                   st.session_state.skills.get('tools', []))
            st.info(f"Copied: {skills_text}")
    
    with col_btn2:
        if st.button("📥 Save Report", use_container_width=True):
            try:
                st.session_state.pdf_bytes = _build_pdf_report_bytes(
                    skills=st.session_state.skills,
                    matching_jobs=st.session_state.matching_jobs,
                    skill_gaps=st.session_state.skill_gaps,
                    market_trends=st.session_state.market_trends,
                )
                date_str = datetime.datetime.now().strftime("%Y-%m-%d")
                st.session_state.pdf_file_name = f"skillsync_report_{date_str}.pdf"
                st.success("PDF generated. Download it below.")
            except ModuleNotFoundError as e:
                st.session_state.pdf_bytes = None
                st.session_state.pdf_file_name = None
                st.error(str(e))

        if st.session_state.pdf_bytes:
            st.download_button(
                "⬇️ Download PDF",
                data=st.session_state.pdf_bytes,
                file_name=st.session_state.pdf_file_name,
                mime="application/pdf",
                use_container_width=True,
            )
    
    with col_btn3:
        if st.button("🔄 New Analysis", use_container_width=True):
            st.session_state.analysis_done = False
            st.session_state.pdf_bytes = None
            st.session_state.pdf_file_name = None
            st.rerun()

elif not st.session_state.analysis_done and user_experience:
    st.info("✨ Click 'Analyze My Profile' to see your personalized career analysis!")

#Footer
st.markdown("---")
st.markdown("""
    <div style="text-align: center; color: #666; font-size: 0.8rem;">
    🎓 SkillSync AI | Built for GeniusLab Hackathon 2026<br>
    Powered by NLP, TF-IDF, and Machine Learning |
    </div>
""", unsafe_allow_html=True)