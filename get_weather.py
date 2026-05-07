import requests, logging, asyncio, aiohttp
from datetime import date

logger = logging.getLogger(__name__)


def get_weather(api_key, city):
    '''Fetch weather data for a given city using OpenWeatherMap API.'''
    parameters = {
        "q": city,
        "appid": api_key,
        "units": "metric"
    }
    url = "http://api.openweathermap.org/data/2.5/weather"

    #attempt to fetch data from the API and handle potential exceptions
    try:
        response = requests.get(url, params=parameters)
    except requests.RequestException as e:
        logger.error(f"Error fetching weather data: {e}")
        return None
    
    #check if the response is successful and extract relevant data
    if response.status_code == 200:
        data = response.json()
        res = {
            "date": date.today().strftime("%Y-%m-%d"),
            "city": data["name"],
            "temperature": data["main"]["temp"],
            "humidity": data["main"]["humidity"],
            "pressure": data["main"]["pressure"],
            "description": data["weather"][0]["description"]
        }
        return res
    else:
        logger.error(f"Failed to fetch weather data for {city}. Status code: {response.status_code}")
        return None
    
async def get_weather_by_city_async(city: str, api_key: str):
    '''Asynchronously fetch weather data for a city from OpenWeatherMap.'''
    url = "http://api.openweathermap.org/data/2.5/weather"
    parameters = {
        "q": city,
        "appid": api_key,
        "units": "metric"
    }
    async with aiohttp.ClientSession() as session:
        try:
            async with session.get(url, params=parameters) as response:
                if response.status == 200:
                    data = await response.json()
                    return {
                        "date": date.today().strftime("%Y-%m-%d"),
                        "city": data["name"],
                        "temperature": data["main"]["temp"],
                        "humidity": data["main"]["humidity"],
                        "pressure": data["main"]["pressure"],
                        "description": data["weather"][0]["description"]
                    }
                else:
                    logger.error(f"Failed to fetch weather data for {city}. Status code: {response.status}")
                    return None
        except Exception as e:
            logger.error(f"Exception occurred while fetching weather for {city}: {e}")
            return None
        
async def main():
    res = await get_weather_by_city_async("London", 'key')
    print(res)
