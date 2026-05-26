import aiohttp
import os
from dotenv import load_dotenv
import asyncio

# .env file se environment variables load karne ke liye
load_dotenv()

async def check_ban(uid: str) -> dict | None:
    """
    Free Fire UID ka ban status check karne ke liye optimized function.
    """
    # API URL setup
    api_url = f"http://raw.thug4ff.xyz/check_ban/{uid}/great"
    
    # Timeout ko 30 seconds kiya taaki 10-15 second lene wali API crash na ho
    timeout = aiohttp.ClientTimeout(total=30) 

    try:
        # Session start ho raha hai
        async with aiohttp.ClientSession(timeout=timeout) as session:
            # API ko request bhej rahe hain
            async with session.get(api_url) as response:
          
                # Agar response code 200 nahi hai toh error handling hogi
                if response.status != 200:
                    print(f"⚠️ API responded with HTTP status: {response.status}")
                    return None

                # JSON data extract kar rahe hain
                response_data = await response.json()
                print(f"🔗 Fresh API Response: {response_data}")

                # Status 200 check (string aur int dono ke liye safe check)
                if str(response_data.get("status")) == "200":
                    data = response_data.get("data")
                    if data: 
                        # Sahi data types ke sath dictionary return kar rahe hain
                        return {
                            "is_banned": int(data.get("is_banned", 0)),
                            "nickname": str(data.get("nickname", "Unknown")),
                            "period": str(data.get("period", "0")),
                            "region": str(data.get("region", "N/A"))
                        }
                
                return None

    except aiohttp.ClientError as e:
        print(f"❌ API request failed for UID {uid}: {e}")
        return None
    except asyncio.TimeoutError:
        print(f"⏳ API request timed out for UID {uid} (30s limit reached).")
        return None
    except Exception as e:
        print(f"⚠️ An unexpected error occurred for UID {uid}: {e}")
        return None
        
