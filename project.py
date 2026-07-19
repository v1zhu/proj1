# project.py


import pandas as pd
import numpy as np
from pathlib import Path
import plotly.express as px


# ---------------------------------------------------------------------
# QUESTION 1
# ---------------------------------------------------------------------


def get_assignment_names(grades):
    cols = grades.columns
    answer = {}
    answer['lab'] = [c for c in cols if 'lab' in c and '-' not in c]
    answer['project'] = [c for c in cols if 'proj' in c and '-' not in c and '_' not in c]
    answer['midterm'] = [c for c in cols if c.lower() == 'midterm']
    answer['final'] = [c for c in cols if c.lower() == 'final']
    answer['disc'] = [c for c in cols if 'discussion' in c and '-' not in c]
    answer['checkpoint'] = [c for c in cols if 'checkpoint' in c and '-' not in c]

    return answer


# ---------------------------------------------------------------------
# QUESTION 2
# ---------------------------------------------------------------------


def projects_overall(grades):
    all_projects = get_assignment_names(grades)['project']
    points = 0
    grades = grades.copy()

    for proj in all_projects:
        total = grades[proj].fillna(0)
        max_col = proj + " - Max Points"
        max_earned = grades[max_col]
        if (proj + '_free_response') in grades.columns:
            total += grades[(proj+'_free_response')].fillna(0)
            max_earned += grades[(proj+'_free_response - Max Points')]
        percentage = total / max_earned
        points += percentage
    answer = points / len(all_projects)
    answer = answer.fillna(0)
    return answer
    
# ---------------------------------------------------------------------
# QUESTION 3
# ---------------------------------------------------------------------


def lateness_penalty(col):
    timeline = pd.to_timedelta(col)

    multiples = pd.Series(1.0, index = col.index)

    for i, j in timeline.items():
        if pd.isna(j):
            multiples[i] = 0.4
        elif j <= pd.Timedelta(hours = 2):
            multiples[i] = 1.0
        elif j <= pd.Timedelta(days = 7):
            multiples[i] = 0.9
        elif j <= pd.Timedelta(days = 14):
            multiples[i] = 0.7
        else:
            multiples[i] = 0.4
    return multiples



# ---------------------------------------------------------------------
# QUESTION 4
# ---------------------------------------------------------------------


def process_labs(grades):
    all_labs = get_assignment_names(grades)['lab']
    changed = pd.DataFrame(index = grades.index)
    grades = grades.copy()
    for labs in all_labs:
        points = grades[labs]
        max_points = grades[labs + " - Max Points"]
        lateness = grades[labs + " - Lateness (H:M:S)"]
        multiples = lateness_penalty(lateness)
        final_score = (points * multiples) / max_points
        final_score = final_score.fillna(0)
        changed[labs] = final_score
    return changed


# ---------------------------------------------------------------------
# QUESTION 5
# ---------------------------------------------------------------------


def labs_overall(processed):
    total = processed.sum(axis = 1)
    minimum = processed.min(axis = 1)

    length = processed.shape[1]
    answer = (total - minimum) / (length - 1)
    answer = answer.fillna(0)

    return answer





# ---------------------------------------------------------------------
# QUESTION 6
# ---------------------------------------------------------------------


def total_points(grades):
    def calculate_all(grades, word):
        grades = grades.copy()
        all_score = get_assignment_names(grades)[word]
        changed = pd.DataFrame(index = grades.index)

        for i in all_score:
            points = grades[i]
            max_points = grades[i + " - Max Points"]
            final_score = points / max_points
            final_score = final_score.fillna(0)
            changed[i] = final_score
        return changed
    
    def sum_all(df):
        total = df.sum(axis =1)
        length = df.shape[1]
        answer = total / length
        answer = answer.fillna(0)
        return answer
    
    processed = process_labs(grades)
    labs_total = labs_overall(processed)
    projects_total = projects_overall(grades)
    checkpoint = calculate_all(grades, 'checkpoint')
    checkpoint_total = sum_all(checkpoint)
    disc = calculate_all(grades, 'disc')
    disc_total = sum_all(disc)
    midterm = calculate_all(grades, 'midterm')
    midterm_total = sum_all(midterm)
    final = calculate_all(grades, 'final')
    final_total = sum_all(final)

    total = (labs_total * 0.2) + (projects_total * 0.30) + (checkpoint_total * 0.025) + (disc_total * 0.025) + (midterm_total * 0.15) + (final_total * 0.3)

    return total




# ---------------------------------------------------------------------
# QUESTION 7
# ---------------------------------------------------------------------


def final_grades(total):
    
    answer = total.copy()

    def letter(x):
        if x >= 0.9:
            return 'A'
        elif x >= 0.8:
            return 'B'
        elif x >= 0.7:
            return 'C'
        elif x >= 0.6:
            return 'D'
        else:
            return 'F'
        
    return answer.apply(letter)


def letter_proportions(total):
    graded = final_grades(total)
    counts = graded.value_counts()
    counts = counts.reindex(['A', 'B', 'C', 'D', 'F'], fill_value=0)
    length  = counts.sum()
    proportions = counts / length
    proportions = proportions.sort_values(ascending = False) 
    return proportions



# ---------------------------------------------------------------------
# QUESTION 8
# ---------------------------------------------------------------------


def raw_redemption(final_breakdown, question_numbers):
    cols = final_breakdown.columns
    all_points = final_breakdown.max().iloc[question_numbers]
    all_points = sum(all_points)

    raw_redempt = final_breakdown[cols[question_numbers]].sum(axis = 1) / all_points
    raw_redempt = raw_redempt.fillna(0)

    copy = final_breakdown.copy()
    copy['Raw Redemption Score'] = raw_redempt
    copy = copy[['PID', 'Raw Redemption Score']]

    return copy
    
def combine_grades(grades, raw_redemption_scores):
    df_merged = pd.merge(grades, raw_redemption_scores, on='PID', how = 'inner')
    return df_merged


# ---------------------------------------------------------------------
# QUESTION 9
# ---------------------------------------------------------------------


def z_score(ser):
    mean = ser.mean()
    std = ser.std(ddof=0)  
    return (ser - mean) / std
    
def add_post_redemption(grades_combined):

    grades_combined['Midterm'] = grades_combined['Midterm'].fillna(0)

    score_all = grades_combined["Midterm"] / grades_combined["Midterm - Max Points"]
    grades_combined['Midterm Score Pre-Redemption'] = score_all
    mean_score = score_all.mean()
    std_score = score_all.std(ddof = 0)

    raw_redempt = (grades_combined['Raw Redemption Score']).fillna(0)
    redempt_z_score = z_score(raw_redempt)

    midterm_z_score = z_score(score_all)
    greater = redempt_z_score > midterm_z_score

    post_redempt = score_all.mask(greater, redempt_z_score * std_score + mean_score)
    post_redempt = post_redempt.clip(upper = 1.0)
    grades_combined['Midterm Score Post-Redemption'] = post_redempt


    return grades_combined



# ---------------------------------------------------------------------
# QUESTION 10
# ---------------------------------------------------------------------


def total_points_post_redemption(grades_combined):
    grades_combined = grades_combined.copy()
    points = total_points(grades_combined)
    redemption = grades_combined["Midterm Score Post-Redemption"] * 0.15
    subtracted = grades_combined['Midterm Score Pre-Redemption'] * 0.15
    points = points - subtracted + redemption

    return points
        
def proportion_improved(grades_combined):
    pre_scores = total_points(grades_combined)
    pre_grades = final_grades(pre_scores)
    
    post_scores = total_points_post_redemption(grades_combined)
    post_grades = final_grades(post_scores)

    increased = np.where(post_grades < pre_grades, 1, 0)
    total_increase = increased.sum()
    percentage = total_increase / len(pre_scores)

    return percentage
    




# ---------------------------------------------------------------------
# QUESTION 11
# ---------------------------------------------------------------------


def section_most_improved(grades_analysis):
    improved = grades_analysis.groupby(['Section']).apply(proportion_improved)
    max_improved = improved.max()
    section = improved[improved == max_improved].index
    return str(section)
    
def top_sections(grades_analysis, t, n):
    grades_analysis = grades_analysis.copy()
    grades_analysis['Final Percent'] = (grades_analysis["Final"] / grades_analysis['Final - Max Points']).fillna(0)
    section_count = grades_analysis.groupby('Section')['Final Percent'].apply(lambda x: np.where(x >= t, 1, 0).sum())
    section_count = section_count[section_count >= n]
    return np.array(section_count)




# ---------------------------------------------------------------------
# QUESTION 12
# ---------------------------------------------------------------------


def rank_by_section(grades_analysis):
    sorted = grades_analysis[['Section','Total Points Post-Redemption','PID']].sort_values(['Section', 'Total Points Post-Redemption', 'PID'], ascending = [True, False, True])
    sorted_counts = sorted.groupby('Section').count()['PID']

    section_rank = []
    for x in sorted_counts.values:
        section_rank = section_rank + list(range(1, x+1))
    sorted = sorted.assign(**{'Section Rank':section_rank})
    return sorted.pivot_table(
        columns = 'Section',
        index = 'Section Rank',
        values = 'PID',
        aggfunc='first').fillna('')



# ---------------------------------------------------------------------
# QUESTION 13
# ---------------------------------------------------------------------


def letter_grade_heat_map(grades_analysis):
    small = grades_analysis.groupby(["Section",'Letter Grade Post-Redemption' ])[['PID']].count()
    total = small.groupby(["Section"])[['PID']].sum()
    small['Letter Percentage'] = small['PID'] / total['PID']
    small = small['Letter Percentage']

    all_grades = ['A', 'B', 'C', 'D', 'F']
    small_unstacked = small.unstack(fill_value=0)
    small_unstacked = small_unstacked.reindex(columns=all_grades, fill_value=0)
    small_arr = small_unstacked.to_numpy()
    small_arr = small_arr.T

    fig = px.imshow(small_arr,
                labels=dict(x="Section", y="Letter Grade Post-Redemption"),
                x=list(small_unstacked.index),
                y=all_grades,
                title="Distribution of Letter Grades by Section",
                color_continuous_scale="Purples"
               )
    
    fig.update_layout(
    font=dict(
        family="Times New Roman",
        size=14,
        color="purple"
    )
)
    
    return fig

