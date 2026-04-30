import aiohttp
import os
from dotenv import load_dotenv
import asyncio

# .env file se environment variables load karne ke liye
load_dotenv()

async def check_ban(uid: str) -> dict | None:
    """
    Free Fire UID ka ban status check karne ke liye function.
    """
    # API URL setup
    api_url = f"http://raw.thug4ff.xyz/check_ban/{uid}/great"
    
    # Timeout settings (10 seconds)
    timeout = aiohttp.ClientTimeout(total=10) 

    try:
        # Session start ho raha hai
        async with aiohttp.ClientSession(timeout=timeout) as session:
            # API ko request bhej rahe hain
            async with session.get(api_url) as response:
          
                # Agar response code 200 nahi hai toh error throw karega
                response.raise_for_status() 

                # JSON data extract kar rahe hain
                response_data = await response.json()

                # Status check aur data extraction logic
                if response_data.get("status") == 200:
                    data = response_data.get("data")
                    if data: 
                        return {
                            "is_banned": data.get("is_banned", 0),
                            "nickname": data.get("nickname", ""),
                            "period": data.get("period", 0),
                            "region": data.get('region', 0)
                        }
                
                # Agar status 200 nahi hai toh None return karega
                return None

    except aiohttp.ClientError as e:
        print(f"API request failed for UID {uid}: {e}")
        return None
    except asyncio.TimeoutError:
        print(f"API request timed out for UID {uid}.")
        return None
    except Exception as e:
        print(f"An unexpected error occurred for UID {uid}: {e}")
        return None