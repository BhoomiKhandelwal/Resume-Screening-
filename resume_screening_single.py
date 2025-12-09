# resume_screening_single.py
import os
import re
import tkinter as tk
from tkinter import filedialog, messagebox, Text, ttk
from pdfminer.high_level import extract_text as pdf_extract
from docx import Document
from PIL import Image
import pytesseract
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

# ---------------- CONFIG ----------------
pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"

# Skills
SKILLS = [
    "python","java","c++","sql","pandas","numpy","excel","powerbi",
    "machine learning","deep learning","nlp","tensorflow","pytorch",
    "html","css","javascript","react","node","django","flask",
    "cloud","aws","azure","git","linux","rest api"
]

# JD Templates
JD_TEMPLATES = {
    "Python Developer":"Looking for Python developer skilled in Django, REST API, MySQL, Git.",
    "Java Developer":"Hiring Java Developer with Spring Boot, Hibernate, MySQL, REST API skills.",
    "Full Stack Web Developer":"Require Full Stack Developer skilled in HTML, CSS, JS, React, NodeJS, MongoDB.",
    "Machine Learning Engineer":"Looking for ML Engineer with experience in ML models, Python, TensorFlow, NLP.",
    "Data Analyst":"Need Data Analyst with strong SQL, Excel, Python, PowerBI/Tableau skills.",
    "AI Engineer":"Hiring AI Engineer with NLP, Deep Learning, Transformers, Python experience.",
    "Cybersecurity Analyst":"Looking for Cybersecurity Analyst with Network Security, SIEM, Linux knowledge.",
    "Cloud Engineer":"Hiring Cloud Engineer with AWS, Azure, Docker, Kubernetes experience.",
    "Backend Developer":"Need Backend Developer skilled in Python, Django, MySQL, REST APIs.",
    "Frontend Developer":"Frontend Developer required with expertise in HTML, CSS, JS, React, UI/UX.",
    "DevOps Engineer":"Hiring DevOps Engineer with CI/CD, AWS, Docker, Kubernetes, Git, Linux skills.",
    "Flutter Mobile Developer":"Looking for Flutter Developer with Dart, Firebase, API integration expertise.",
    "Software Tester (QA)":"Looking for QA Tester with Automation Testing, Selenium, Python/Java knowledge."
}

# Normalize text
def normalize(text):
    return re.sub(r"[^a-z0-9\s]", " ", text.lower())

def extract_skills(text):
    clean = normalize(text)
    return [s for s in SKILLS if s in clean]

def years_exp(text):
    clean = text.lower()
    m = re.findall(r"(\d{1,2})\s*(?:year|years|yrs|yr)", clean)
    return int(m[0]) if m else 0

# Extract Text
def extract_text(path):
    ext = os.path.splitext(path)[1].lower()
    try:
        if ext == ".pdf":
            return pdf_extract(path)
        if ext in (".docx",".doc"):
            d = Document(path)
            return "\n".join(p.text for p in d.paragraphs)
        if ext in (".txt",".md"):
            return open(path,"r",encoding="utf-8",errors="ignore").read()
        if ext in (".png",".jpg",".jpeg",".tiff",".bmp"):
            return pytesseract.image_to_string(Image.open(path))
    except:
        return ""
    return ""

# Compute Score
def compute_score(jd, res):
    try:
        vect = TfidfVectorizer(stop_words="english")
        X = vect.fit_transform([jd,res])
        cos = float(cosine_similarity(X[0],X[1])[0][0])
    except:
        cos = 0.0

    jd_sk = extract_skills(jd)
    res_sk = extract_skills(res)
    overlap = len(set(jd_sk)&set(res_sk)) / (len(jd_sk) or 1)
    exp = years_exp(res)
    score = 0.6*cos + 0.3*overlap + 0.1*(exp/10)

    return cos, jd_sk, res_sk, overlap, exp, score


# ---------------- GUI APP ----------------
class ResumeApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Resume Screening")
        self.root.geometry("1250x760")
        self.root.configure(bg="#e8f1f5")   # Soft light blue background

        # ------------ Header Gradient ------------
        header = tk.Canvas(root, height=100, highlightthickness=0)
        header.pack(fill="x")

        # Gradient (Blue → Teal)
        for i in range(100):
            r = int(0 + (0)*(i/100))
            g = int(119 + (180-119)*(i/100))
            b = int(182 + (230-182)*(i/100))
            color = f"#{r:02x}{g:02x}{b:02x}"
            header.create_line(0, i, 2000, i, fill=color)

        header.create_text(620, 50, text="Resume Screening",
                           fill="white", font=("Segoe UI", 26, "bold"))

        # Main container
        main = tk.Frame(root, bg="#e8f1f5")
        main.pack(fill="both", expand=True, padx=18, pady=12)

        # ------------ LEFT PANEL ------------
        left = tk.Frame(main, bg="white", bd=0, relief="flat")
        left.place(relx=0.02, rely=0.02, relwidth=0.40, relheight=0.95)

        tk.Label(left, text="Job Description Templates",
                 font=("Segoe UI", 14, "bold"), bg="white", fg="#2b3a55").pack(pady=12)

        self.jd_dropdown = tk.StringVar()
        self.jd_dropdown.set("Select JD Template")
        jd_menu = ttk.Combobox(left, textvariable=self.jd_dropdown,
                               values=list(JD_TEMPLATES.keys()), state="readonly")
        jd_menu.pack(pady=6)

        tk.Button(left, text="Load Template", command=self.load_jd_template,
                  bg="#4f77aa", fg="white", bd=0, width=20,
                  activebackground="#3f6595").pack(pady=6)

        tk.Label(left, text="Job Description (Editable):",
                 font=("Segoe UI", 11, "bold"), bg="white", fg="#2b3a55").pack(pady=6)

        self.jd_box = Text(left, width=56, height=12,
                           bd=1, relief="solid", font=("Segoe UI", 10))
        self.jd_box.pack(pady=6)

        # Buttons with new color scheme
        btn_style = {
            "bd":0, "width":25, "fg":"white",
            "font":("Segoe UI", 10, "bold"),
            "activeforeground":"white"
        }

        tk.Button(left, text="Select Single Resume",
                  command=self.load_resume, bg="#1e88e5",
                  activebackground="#1565c0", **btn_style).pack(pady=8)

        tk.Button(left, text="Run Single Screening",
                  command=self.run_screening, bg="#ff7043",
                  activebackground="#e64a19", **btn_style).pack(pady=6)

        tk.Button(left, text="Select Folder (Multi-Resume)",
                  command=self.select_folder, bg="#43a047",
                  activebackground="#2e7d32", **btn_style).pack(pady=8)

        tk.Button(left, text="Run Multi-Resume Screening",
                  command=self.run_folder_screening, bg="#1b9c63",
                  activebackground="#0e7e4a", **btn_style).pack(pady=6)

        tk.Button(left, text="Export Results to CSV",
                  command=self.export_csv, bg="#6f42c1",
                  activebackground="#59329d", **btn_style).pack(pady=8)

        # ------------ RIGHT PANEL ------------
        right = tk.Frame(main, bg="white", bd=0, relief="flat")
        right.place(relx=0.44, rely=0.02, relwidth=0.54, relheight=0.95)

        tk.Label(right, text="Screening Results (Click row to view summary)",
                 font=("Segoe UI", 14, "bold"), bg="white",
                 fg="#2b3a55").pack(pady=12)

        # Treeview style
        style = ttk.Style()
        style.theme_use("default")
        style.configure("Treeview",
                        background="white",
                        foreground="#2b3a55",
                        rowheight=30,
                        fieldbackground="white",
                        font=("Segoe UI", 10))
        style.map("Treeview",
                  background=[("selected","#b2ebf2")],
                  foreground=[("selected","black")])

        columns = ("filename","score","skill_pct","years")
        self.table = ttk.Treeview(right, columns=columns, show="headings")

        # Column headings
        self.table.heading("filename", text="Resume Name")
        self.table.heading("score", text="Score")
        self.table.heading("skill_pct", text="Skill Match %")
        self.table.heading("years", text="Experience")

        self.table.column("filename", width=420)
        self.table.column("score", width=80, anchor="center")
        self.table.column("skill_pct", width=120, anchor="center")
        self.table.column("years", width=110, anchor="center")

        self.table.pack(fill="both", expand=False, padx=12, pady=10)
        self.table.bind("<<TreeviewSelect>>", self.show_summary)

        # Summary box
        self.summary_box = Text(right, height=12, font=("Segoe UI", 10),
                                bd=1, relief="solid", bg="#f4f9ff")
        self.summary_box.pack(fill="both", expand=True, padx=12, pady=10)

        self.resume_text = ""
        self.folder_path = ""
        self.multi_results = []

    # ---------- All Functions remain exactly same ----------
    def load_jd_template(self):
        jd = self.jd_dropdown.get()
        if jd in JD_TEMPLATES:
            self.jd_box.delete(1.0, tk.END)
            self.jd_box.insert(tk.END, JD_TEMPLATES[jd])
            messagebox.showinfo("Loaded", f"{jd} JD Loaded!")

    def load_resume(self):
        f = filedialog.askopenfilename()
        if f:
            self.resume_text = extract_text(f)
            messagebox.showinfo("Loaded", os.path.basename(f))

    def run_screening(self):
        jd = self.jd_box.get(1.0, tk.END).strip()
        if not jd or not self.resume_text:
            messagebox.showerror("Error","Select JD and resume first.")
            return
        cos,jd_sk,res_sk,over,exp,score = compute_score(jd,self.resume_text)
        txt = (
            f"Final Score: {round(score,3)}\n"
            f"Similarity: {round(cos,3)}\n"
            f"Skill Match: {round(over*100,2)}%\n"
            f"Experience: {exp} years\n\n"
            f"JD Skills: {', '.join(jd_sk)}\n"
            f"Resume Skills: {', '.join(res_sk)}"
        )
        self.summary_box.delete(1.0, tk.END)
        self.summary_box.insert(tk.END, txt)

    def select_folder(self):
        f = filedialog.askdirectory()
        if f:
            self.folder_path = f
            messagebox.showinfo("Selected", f)

    def run_folder_screening(self):
        if not self.folder_path:
            messagebox.showerror("Error","Select a folder.")
            return
        jd = self.jd_box.get(1.0, tk.END).strip()
        if not jd:
            messagebox.showerror("Error","Enter JD.")
            return

        self.multi_results = []
        self.table.delete(*self.table.get_children())

        for f in os.listdir(self.folder_path):
            p = os.path.join(self.folder_path,f)
            if not os.path.isfile(p): continue
            txt = extract_text(p)
            if not txt.strip(): continue

            cos,jd_sk,res_sk,over,exp,score = compute_score(jd,txt)

            self.table.insert("", "end",
                              values=(f,round(score,3),f"{round(over*100,2)}%",exp))

            self.multi_results.append({
                "filename":f,
                "path":p,
                "cosine_similarity":cos,
                "skill_match_%":over*100,
                "experience_years":exp,
                "final_score":score,
                "matched_skills":", ".join(res_sk),
                "jd_skills":", ".join(jd_sk)
            })

        messagebox.showinfo("Done","Screening Completed!")

    def show_summary(self, event):
        sel = self.table.selection()
        if not sel: return
        fname = self.table.item(sel[0])["values"][0]
        rec = next((r for r in self.multi_results if r["filename"]==fname),None)
        if not rec: return

        txt = (
            f"Resume: {rec['filename']}\n\n"
            f"Final Score: {round(rec['final_score'],3)}\n"
            f"Similarity: {round(rec['cosine_similarity'],3)}\n"
            f"Skill Match: {round(rec['skill_match_%'],2)}%\n"
            f"Experience: {rec['experience_years']} years\n\n"
            f"JD Skills: {rec['jd_skills']}\n"
            f"Matched Skills: {rec['matched_skills']}\n"
        )
        self.summary_box.delete(1.0, tk.END)
        self.summary_box.insert(tk.END, txt)

    def export_csv(self):
        if not self.multi_results:
            messagebox.showerror("Error","No results!")
            return
        df = pd.DataFrame(self.multi_results)
        f = filedialog.asksaveasfilename(defaultextension=".csv")
        if f:
            df.to_csv(f, index=False)
            messagebox.showinfo("Saved","CSV Exported!")


# ---------------- Run ----------------
root = tk.Tk()
ResumeApp(root)
root.mainloop()
