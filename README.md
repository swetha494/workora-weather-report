## How I checked it

- `python check.py` runs the checks that came with the task. All 15 checks passed.
- I manually tested saved weather data, valid and invalid city names, city selection using a country name, empty input, internet connection errors and timeout handling.

## Sample output

```text
Weather Report: Pune, Maharashtra, India

Current Weather
Temperature: 24.6 °C
Condition: mainly clear

Today's Forecast
Lowest temperature: 17.8 °C
Highest temperature: 30.9 °C
Chance of rain: 5%
Maximum wind speed: 11.2 km/h
Forecast condition: partly cloudy

Weather data by Open-Meteo.com
```

## Errors it handles

- Unknown city: Displays a friendly message suggesting the correct spelling or country name.
- No internet: Displays a message asking the user to check their internet connection.
- Slow answer: Displays a timeout message when the weather service does not respond within the specified time.

## Data

Weather data by [Open-Meteo.com](https://open-meteo.com/), under the [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) licence. The API is free for non-commercial use and needs no key.

## What this project taught me

I learned how to work with public APIs using Python Requests and handle JSON responses. I also learned how to manage errors such as invalid city names, connection failures and timeouts. Next, I would like to improve the project by adding a more detailed weather report and a user-friendly interface.