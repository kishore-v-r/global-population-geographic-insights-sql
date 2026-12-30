# LinkedIn post — Project 5 (ready to post; replace [GITHUB_LINK] before posting)

🌍 Project 5 of my Sapphire IQ AI/ML Internship: Global Population & Geographic Insights Using SQL

I analysed the MySQL World Database — 239 countries, 4,079 cities and 984 language records — entirely with SQL, and turned it into management-ready reports.

What I built:
✅ 9 numbered SQL files: schema & loading, exploration, most populated countries/cities, continent & region distribution, JOINs (capital cities, cities per country), language analysis
✅ Report views (continent summary, capital cities, language speakers, country report card)
✅ Stored procedures to automate reports — sp_country_report, sp_continent_report, sp_top_cities, sp_management_summary
✅ Triggers + an audit log table that tracks every population INSERT / UPDATE / DELETE with old and new values
✅ Python pipeline that runs every query, exports 18 result CSVs, 8 charts and a PDF report

Key findings from the data (World DB snapshot, circa 2000):
📌 Asia holds 60.95% of world population — more than Africa, Europe and the Americas combined
📌 China (21.02%) + India (16.68%) together were 37.7% of humanity in this snapshot
📌 Mumbai was the largest listed city at 10.5M, while Seoul alone was 21.31% of South Korea
📌 Chinese (~1.19B estimated speakers) leads Hindi and Spanish; English is only 4th by speakers but official in the most countries (44)
📌 SQL data-quality checks even caught inconsistencies in the source data — like capitals exceeding 100% of their country's population

Biggest learning: good SQL is not just SELECT queries — views, stored procedures and triggers turn one-time analysis into a reporting system that stays correct as data changes.

🔗 GitHub: [GITHUB_LINK]

Grateful to my mentors Ashish Rajput and Sona Das at Sapphire IQ for the guidance.

#SQL #MySQL #DataAnalysis #DataScience #AI #MachineLearning #Internship #SapphireIQ #VelammalEngineeringCollege #Database #Analytics
