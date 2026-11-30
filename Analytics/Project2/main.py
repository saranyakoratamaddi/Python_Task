#Title: IGN
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
#======================================================
#Scenario 1: Data Loading & Preprocessing 
#You are given the ign.csv dataset containing game reviews.
#=======================================================
"""
Tasks: 
1. Load the dataset using Pandas. 
2. Display: 
○ First 5 rows (head()) 
○ Last 5 rows (tail()) 
○ Shape of dataset 
3. Remove the unnecessary column: 
○ "Unnamed: 0" (index column) 
4. Check for missing values in: 
○ score, genre, platform 
5. Handle missing values: 
○ Fill numeric column score with mean 
○ Fill categorical column genre with mode 
6. Ensure correct data types: 
○ score → float 
○ release_year, release_month, release_day → integer.
"""


df=pd.read_csv('ign.csv')
print("First 5 rows")#It displays first 5 rows
print(df.head())
print("Last 5 rows")
print(df.tail())#It displays last 5 rows
print("Shape of Dataset")
print(df.shape)#shape of the dataset
if 'unnamed:0' in df.columns:
    df=df.drp(columns['Unnamed:0'])#It removes unnesessary columns
print("missing values")
print(df[['score','genre','platform']].isnull().sum())#checks missing values in these columns
df['score']=df['score'].fillna(df['score'].mean())#it fills numeric column Score with Mean
df['genre']=df['genre'].fillna(df['genre'].mode()[0])#it fills categorical column with mode
df['score']=df['score'].astype(float)#it changes score datatype as float
date_cols=['release_year','release_month','release_day']
df[date_cols]=df[date_cols].astype(int)#making these three colums into integer datatype
print("Updated Data Types:")
print(df.dtypes)

#==============================================================
#==============================================================
#Scenario 2: Line Graph (Score Trend) + Save 
#You want to analyze how game scores change over time. 
#==============================================================
#================================================================
"""
Tasks: 
1. Group data by release_year. 
2. Calculate average score per year using Pandas. 
3. Convert results into NumPy arrays. 
4. Plot a line graph: 
○ X-axis → release_year 
○ Y-axis → average score 
5. Add: 
○ Title: "Average Game Score Over Years" 
○ Axis labels 
6. Save the graph: plt.savefig("avg_score_trend.png")
"""""
#Grouping data by release_year and calculating avg score
avg_score_year=df.groupby('release_year')['score'].mean()
years=np.array(avg_score_year.index)
avg_scores=np.array(avg_score_year.values)
#ploting line graph
plt.figure(figsize=(10,15))
plt.plot(years,avg_scores,marker='o',linestyle='-',color='black')
plt.title("Average Game Score Over Years")
plt.xlabel("Release Year")
plt.ylabel("Average Score")
plt.grid(False)
plt.savefig("avg_score_trend.png")

#==================================================
#==================================================
#Scenario 3: Filtering + Bar Chart + Save 
#You want to compare top platforms. 
#==================================================
#===================================================
"""
Tasks: 
1. Filter dataset where: 
○ score > 7 
2. Count number of high-rated games per platform. 
3. Select top 10 platforms using Pandas. 
4. Convert data into NumPy arrays. 
5. Plot a bar chart: 
○ X-axis → platform 
○ Y-axis → count of games 
6. Rotate x-axis labels for readability. 
Save the graph: plt.savefig("top_platforms_bar.png")
"""
#=========================================================
#==========================================================
#filter dataset score > 7
high_rated=df[df['score']>7]
#Count number of high-rated games per platform.
platform_counts=high_rated['platform'].value_counts()
top=platform_counts.head(10)            # Select top 10 platforms using Pandas. 
platforms=np.array(top.index)
counts=np.array(top.values)#coverting data to numpy array
plt.figure(figsize=(10,10))
plt.bar(platforms,counts,color='skyblue')
plt.title("Top 10 platforms by high rated games")
plt.xlabel("Platform")
plt.ylabel("Count of Games")
plt.xticks(rotation=70)
plt.savefig("top_platforms_bar.png")


#=======================================================================
#=======================================================================

#Scenario 4: Aggregation + Pie Chart + Save 
#You want to analyze genre distribution. 
#========================================================================
#========================================================================
""""
Tasks: 
1. Count the number of games per genre. 
2. Select top 5 genres using Pandas. 
3. Prepare labels and values. 
4. Plot a pie chart: 
○ Labels → genre 
○ Values → count 
5. Add percentage labels (autopct). 
Save the graph: plt.savefig("genre_distribution.png")
"""""
#========================================================================
#========================================================================
genre_count=df['genre'].value_counts()
top_genre=genre_count.head(5)
genre=np.array(top_genre.index)
counts=np.array(top_genre.values)
plt.figure(figsize=(8,8))
plt.pie(counts,labels=genre,autopct='%1.1f%%',startangle=90)
plt.title("Top 5 Genre Distribution")
plt.savefig("genre_distribution.png")

#=========================================================================
#=========================================================================

#Scenario 5: Advanced Analysis + Multiple Graphs 
#You are asked to perform a detailed analysis of review patterns. 
#==========================================================================
#===========================================================================
""""
Part 1: Feature Engineering 
1. Create a new column: 
○ score_category: 
■ score >= 9 → "Excellent" 
■ 7 <= score < 9 → "Good" 
■ < 7 → "Average" 
2. Convert editors_choice: 
○ Y → 1, N → 0
"""""
#===========================================================================
#===========================================================================

conditions=[df['score']>=9,(df['score']>=7)&(df['score']<9),df['score']<7]
choices=['Excellent','Good','Average']
df['score_cat']=np.select(conditions,choices,default='unknown')
df['editors_choice']=df['editors_choice'].map({'Y':1,'N':0})
#============================================================================
"""
Part 2: NumPy Analysis 
3. Use NumPy to: 
○ Calculate yearly score growth using np.diff() on average yearly scores
"""
#==============================================================================
yearly_score_avg=df.groupby('release_year')['score'].mean().sort_index()
yearly_score_growth=np.diff(yearly_score_avg.values)
growth_df=pd.DataFrame({'Year':yearly_score_avg.index[1:],'score_growth':yearly_score_growth})
print(growth_df)


#===============================================================================
"""
Part 3: Visualizations 
======================================================
Line Graph 
4. Plot trend of: 
○ Average score per release_year 
========================================================
Stacked Bar Chart 
5. Show count of: 
○ score_category per release_year 
===========================================================
Histogram 
6. Plot distribution of: 
○ score
"""
#==============================================================================
yearly_avg=df.groupby("release_year")["score"].mean().sort_index()
plt.figure(figsize=(8,4))
plt.plot(yearly_avg.index,yearly_avg.values,marker='o')
plt.title("Average Score per Release Year")
plt.xlabel("Release Year")
plt.ylabel("Average Sore")
plt.grid(True)
plt.savefig("score_trend.png")
df["score_category"]=pd.cut(df["score"],bins=3,labels=["Low","Medium","High"],include_lowest=True)
category_counts=(df.groupby(["release_year","score_category"]).size().unstack(fill_value=0))
category_counts.plot(kind="bar",stacked=True,figsize=(9,5))
plt.title("Count of score category per release year")
plt.xlabel("Release Year")
plt.ylabel("Counts")
plt.legend(title="Score Category")
plt.savefig("score_category_stacked.png")
plt.figure(figsize=(8,4))
plt.hist(df["score"].dropna(),bins=15,edgecolor="black")
plt.title("Distribution of Score")
plt.xlabel("Score")
plt.ylabel("Frequency")
plt.savefig("score_distribution.png")
plt.show()
#Part 4: Save All Graphs 
'''plt.savefig("score_trend.png") 
plt.savefig("score_category_stacked.png") 
plt.savefig("score_distribution.png") 
#=====================================================
Part 5: Insights 
Identify: 
● Which years had highest scores 
● Whether high scores increased over time 
● If editors_choice correlates with high scores'''

top_years = df.groupby('release_year')['score'].mean().sort_values(ascending=False)
print("Top 5 years by average score:")
print(top_years.head(5))
print("-" * 40) # 2. Whether high scores increased over time # Define "high score" (e.g., score >= 8.0 or score_category == 'Great'/'Amazing')
# Count high scores per year and check the trend over time
high_scores_per_year = df[df['score'] >= 8.0].groupby('release_year').size()
print("Number of high-scoring games (>= 8.0) per year:")
print(high_scores_per_year) # Optional: Check correlation between release_year and average score/high score count
trend_corr = high_scores_per_year.index.to_series().corr(high_scores_per_year)
print(f"\nCorrelation between year and count of high scores: {trend_corr:.2f}")
print("-" * 40) # 3. If editors_choice correlates with high scores # Convert editors_choice ('Y'/'N' or True/False) to numeric (1/0) if needed
df['editors_choice_num'] = df['editors_choice'].map({'Y': 1, 'N': 0, True: 1, False: 0}) # Calculate Pearson correlation with score
ec_correlation = df['editors_choice_num'].corr(df['score'])
print(f"Correlation between Editor's Choice and Score: {ec_correlation:.2f}") # Compare average scores with and without Editor's Choice
print("\nAverage score by Editor's Choice:")
print(df.groupby('editors_choice')['score'].mean())




















