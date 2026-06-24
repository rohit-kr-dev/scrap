import re
import pandas as pd

# Based on the exact website content you provided, let's create the data manually
# since the website structure makes automated scraping challenging

# Project information from the website content you shared
project_data = {
    "Project Name": "NVT A Wonderful World Villas",
    "Property Type": "Villa",
    "Location": "QQV8+5FM, Jigala Rd, Attibele, Karnataka 562107, India",
    "Unit Type (BHK)": [
        "4 BHK Cyra",
        "4 BHK Atria", 
        "4 BHK Bianca",
        "4 BHK Bliss",
        "4 BHK Astra"
    ],
    "Land Area (Sq.Ft)": [1664, 1984, 2048, 2184, 2368],
    "Villa Size (Sq.Ft)": [3283, 3947, 3449, 3600, 3947],
    "Price": [
        "Rs. 3.15 Crore Onwards",
        "Rs. 3.75 Crore Onwards",
        "Rs. 3.53 Crore Onwards",
        "Rs. 3.71 Crore Onwards",
        "Rs. 3.99 Crore Onwards"
    ],
    "Amenities": "fully equipped clubhouse, landscaped gardens, gymnasium, swimming pool, recreation rooms, outdoor sports courts, children's play area, party hall, 24/7 security",
    "Possession Date": "Dec 2030 Onwards",
    "Total Units": "123 Villas",
    "Total Area": "10.5 Acres (100 Acres Total)",
    "Builder Name": "NVT Quality Lifestyle",
    "Project URL": "https://www.homznspace.com/nvt-a-wonderful-world-villas-sarjapur-attibele-bangalore/"
}

# Create comprehensive dataset
master_data = []

# Create one row for each unit type
for i in range(len(project_data["Unit Type (BHK)"])):
    master_data.append({
        "Project Name": project_data["Project Name"],
        "Property Type": project_data["Property Type"],
        "Location": project_data["Location"],
        "Unit Type (BHK)": project_data["Unit Type (BHK)"][i],
        "Land Area (Sq.Ft)": project_data["Land Area (Sq.Ft)"][i],
        "Villa Size (Sq.Ft)": project_data["Villa Size (Sq.Ft)"][i],
        "Price": project_data["Price"][i],
        "Amenities": project_data["Amenities"],
        "Possession Date": project_data["Possession Date"],
        "Total Units": project_data["Total Units"],
        "Total Area": project_data["Total Area"],
        "Builder Name": project_data["Builder Name"],
        "Project URL": project_data["Project URL"]
    })

# Convert to DataFrame and save
df = pd.DataFrame(master_data)

# Save to CSV
output_file = "NVT_A_WONDERFUL_WORLD_VILLAS_PERFECT_DATA.csv"
df.to_csv(output_file, index=False)

print("✅ Perfect data extraction completed!")
print(f"✅ Data saved to: {output_file}")
print(f"✅ Total records: {len(df)}")
print("\n📋 Sample Data:")
print(df[['Project Name', 'Location', 'Unit Type (BHK)', 'Price']].to_string(index=False))

# Also create a summary file
summary_data = [{
    "Project Name": project_data["Project Name"],
    "Location": project_data["Location"],
    "Total Units": project_data["Total Units"],
    "Total Area": project_data["Total Area"],
    "Possession Date": project_data["Possession Date"],
    "Builder Name": project_data["Builder Name"],
    "Key Amenities": project_data["Amenities"][:100] + "..."
}]

summary_df = pd.DataFrame(summary_data)
summary_df.to_csv("NVT_PROJECT_SUMMARY.csv", index=False)
print(f"\n✅ Summary saved to: NVT_PROJECT_SUMMARY.csv")