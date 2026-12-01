# DART Commute Analysis

## Assignment Proposal

### Project Description

This project records and analyses my personal DART commute data.

The dataset is based on my journeys. Each row represents one commute and includes the scheduled departure time, actual departure time, delay, weather, seat availability, total travel time and arrival time.

The aim of the project is to investigate patterns in my DART journeys and find out which factors may be related to delays and travel time.

---

## Research Questions

The project will investigate the following questions:

1. Is the DART usually more delayed during rainy weather?
2. How does the departure delay affect my total travel time?
3. Are there patterns in journey time and seat availability across different journeys?

---

## Data Dictionary

| Column | Type | Unit / Values | Description |
|---|---|---|---|
| date | Date stored as text | YYYY/M/D or YYYY/MM/DD | Date of the journey |
| scheduled_time | Time | HH:MM | Scheduled DART departure time |
| actual_time | Time | HH:MM | Actual DART departure time |
| delay_minutes | Integer | minutes | Recorded departure delay |
| weather | Categorical | rain / cloudy / sunny | Weather recorded for the journey |
| got_seat | Categorical | yes / no | Whether I got a seat |
| travel_time | Integer | minutes | Total journey time |
| arrival_time | Time | HH:MM | Arrival time |

---

## Data Collection Method

The project uses a CSV file containing my DART journey records. I entered the information manually and used DART timetable information to check scheduled departure times. The recorded information includes journey times, delays, weather and seat availability.

The dataset is stored in `data/commute.csv`. The final data covers journeys from 20 October to 1 December 2026. There are gaps between some dates, so the dataset does not represent every day in that period.

---

## Proposal Development

The first version of the project used Python to read the CSV, store the records in SQLite and perform SQL and pandas analysis. I then used matplotlib to create three charts and added a terminal menu to choose between them.

### DART Delay by Date

This line chart shows how the departure delay changes across recorded journeys.

![DART delay by date](images/Old_version/delay_by_date.png)

### Average DART Delay by Weather

This bar chart compares average departure delays under different weather conditions.

![Average delay by weather](images/Old_version/delay_by_weather.png)

### Delay vs Travel Time

This scatter chart compares departure delay and total journey time.

![Delay vs travel time](images/Old_version/delay_vs_travel_time.png)

The earlier terminal application is preserved in `old_terminal_main.py` as part of the project development history.

---

# Final Assignment Development

## Final Application

I developed the original terminal version into a desktop application using Tkinter. The final version is `main.py`. It keeps the CSV, SQLite, pandas and matplotlib work, but presents the results in a GUI instead of relying on terminal choices and separate chart windows.

![Final GUI overview](images/New_version/gui_overview.png)

### How the Program Works

1. Python uses `csv.DictReader` to read `data/commute.csv` and converts the numerical columns to integers.
2. SQLite stores the commute records. SQL queries are used for totals, averages, filtering and monthly top-five delays.
3. `pd.read_sql()` loads the database table into a pandas DataFrame. pandas groups data by date, weekday, weather and seat availability.
4. matplotlib creates the line, bar, scatter and pie charts.
5. Tkinter displays the records, statistics and charts in one interactive window.

### Main GUI Features

| Page | Purpose |
|---|---|
| Overview | Shows total journeys and average delay |
| Commute Records | Displays the stored journey records in a table |
| Delay Analysis | Shows delay by date, delay by weekday and delay vs travel time |
| Weather Analysis | Compares weather results, changes charts and filters records by weather |
| Travel Time & Seats | Compares travel times and shows the proportion of journeys with a seat |
| Longest Delays | Selects a month and displays that month's five longest departure delays |

The interface also has a Quit button to close the application.

### GUI Screenshots

**Commute Records**

![Commute records](images/New_version/gui_records.png)

**Delay Analysis**

![Delay analysis](images/New_version/gui_delay_analysis.png)

**Weather Analysis**

![Weather analysis](images/New_version/gui_weather_analysis.png)

**Travel Time & Seats**

![Seat analysis](images/New_version/gui_seats.png)

**Monthly Longest Delays**

![Monthly longest delays](images/New_version/gui_monthly_delays.png)

---

## Findings from the Final Dataset

The final CSV contains **30 recorded journeys and 8 columns**, from **20 October to 1 December 2026**. The average departure delay is **1.73 minutes**. All results below are based only on these records, not the whole DART network.

### 1. Delay by Day of the Week

Monday has the highest average departure delay in my dataset: **2.80 minutes across five journeys**. The other weekdays have lower averages. This could be related to busier commuting periods or train scheduling at the start of the working week, but I did not record passenger numbers or scheduling problems, so these are only possible explanations.

The weekday comparison is limited by the number of records, especially as Saturday has only one journey and Sunday has no recorded journeys.

### 2. Monthly Delays and Possible Future Analysis

October has an average departure delay of **2.71 minutes across seven journeys**, compared with **1.50 minutes across 22 journeys in November**. The only recorded journey in December has no departure delay, but one journey is not enough to compare months fairly.

The monthly Top 5 feature allows me to find the journeys with the highest delays in a selected month. In future, I could add a choice to show the top 10 delays and collect more journeys. With more data, I could compare monthly average delay and travel time more reliably.

### 3. Weather, Delay and Travel Time

| Weather | Journeys | Average delay | Average travel time |
|---|---:|---:|---:|
| Rain | 9 | 2.44 minutes | 32.44 minutes |
| Sunny | 12 | 1.58 minutes | 29.33 minutes |
| Cloudy | 9 | 1.22 minutes | 27.78 minutes |

Rain has the highest average delay and travel time in my records. However, cloudy journeys have lower averages than sunny journeys. This means my data does not show that every type of non-sunny weather is associated with worse journeys.

The sample is small, and other factors could affect the results. More records would help me check whether these differences continue. The delay vs travel-time scatter chart also shows a positive relationship in this sample (correlation approximately **0.35**), but it does not prove that one causes the other.

### 4. Seat Availability

I got a seat on **15 journeys** and did not get a seat on **15 journeys**, so the seat availability chart shows an exact **50% / 50% split**.

The average travel time was **30.87 minutes with a seat** and **28.73 minutes without a seat**. This does not mean getting a seat increases travel time; it may reflect differences between the journeys.

In future, I could compare seat availability with weather and departure time to see whether certain conditions make it harder to find a seat.

---

## Development and Reflection

The project started as a terminal-based application. I first worked on reading the CSV, creating the SQLite database and checking SQL and pandas results. I then added three matplotlib charts and a terminal menu.

The later version uses Tkinter to show the same core data in a more convenient interface. I also added weather filtering, charts that can be changed inside the window, and a month selector for the top five delays. Keeping `old_terminal_main.py` makes it possible to see the earlier version alongside the final application.

One challenge was understanding how Python functions pass SQL and pandas results to the charts and the interface. Working through the functions and their return values helped me understand the program better. I also learned that a working chart does not necessarily mean there is enough data to make a strong conclusion.

The main limitation is the dataset size and the gaps between journeys. Future improvements could include collecting more data, comparing monthly patterns over a longer period, and adding more filters for travel time and seat availability.

Development assistance: During the development process, I further learned about the graphical user interface development of matplotlib and Tkinter through online resources, which effectively filled in the gaps I had. During the process of modifying and debugging the interfaces of these two parts, I used AI-assisted tools. For the entire process of developing the application program, I conducted code review, testing, and modification. The SQL/Pandas and general code parts of the project were completed by myself, while the final versions of the Tkinter and matplotlib parts were obtained after AI teaching guidance and my joint efforts in the final debugging.

---

## How to Run

1. Download or clone this repository.
2. Make sure Python, pandas and matplotlib are available, with Tkinter support.
3. Open a terminal in the main project folder.
4. Run:

   ```bash
   python main.py
   ```

5. Use the left-hand menu to explore the application and click **Quit** to close it.

To run the previous terminal version:

```bash
python old_terminal_main.py
```

Both versions should be run from the project folder because they use relative paths to the `data` directory.

## Repository Structure

```text
dart_commute_analysis/
├── README.md
├── main.py
├── old_terminal_main.py
├── data/
│   ├── commute.csv
│   └── commute.db
└── images/
    ├── Old_version/
    │   ├── Pholder.txt
    │   ├── delay_by_date.png
    │   ├── delay_by_weather.png
    │   └── delay_vs_travel_time.png
    └── New_version/
        ├── Pholder.txt
        ├── gui_overview.png
        ├── gui_records.png
        ├── gui_delay_analysis.png
        ├── gui_weather_analysis.png
        ├── gui_seats.png
        └── gui_monthly_delays.png
```
