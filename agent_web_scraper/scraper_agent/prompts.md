Fetch https://manouba.tecnocasa.tn/biens-a-vendre using your Scrapling MCP tool and extract only the raw listing fields (title/type, location, price, surface/rooms, URL) for each listing on the page. Do not include full page HTML in your response, and do not clean or normalize any values (keep raw text like S+2, Terrain, Etage de villa, raw prices, and raw surface strings as they appear). Immediately call `save_raw_listings` with the extracted records, then reply with only a brief summary of how many records were saved and the output file path.

Fetch
https://kahimm.com/fr/residence-lac-azur?utm_source=Google&utm_medium=Formulaire&utm_campaign=Search%20lac%20azur%20tunisie&gad_source=1&gad_campaignid=23900550396&gbraid=0AAAAABZtCAQsaxJKgeY9YMG3mwykDozcn&gclid=CjwKCAiA54PZBhAqEiwAqaOYd9PIz3yYYit-w4rlslVgJN7ouQb8G3eFmesG2Tjz87Gda2KPhjgGjBoCzSIQAvD_BwE#units using your Scrapling MCP tool and extract only the raw listing fields (title/type, location, price, surface,rooms) for each listing on the page. Do not include full page HTML in your response, and do not clean or normalize any values (keep raw text like S+2, Terrain, Etage de villa, raw prices, and raw surface strings as they appear). Immediately call `save_raw_listings` with the extracted records, then reply with only a brief summary of how many records were saved and the output file path

Fetch
https://www.tecnocasa.tn/vendre/appartement/nord-est-ne/grand-tunis.html?view=36.986143058744446,10.51293249732987,36.650994653776706,9.983968502672724&zoom=10.09 using your Scrapling MCP tool and extract only the raw listing fields (title/type, location, price, surface,rooms) for each listing on the page. Do not include full page HTML in your response, and do not clean or normalize any values (keep raw text like S+2, Terrain, Etage de villa, raw prices, and raw surface strings as they appear). Immediately call `save_raw_listings` with the extracted records, then reply with only a brief summary of how many records were saved and the output file path

fetch https://www.tecnocasa.tn/vendre/appartement/nord-est-ne/grand-tunis.html/pag-2 using your Scrapling MCP tool and extract only the raw listing fields (title/type, location, price, surface,rooms) for each listing on the page. Do not include full page HTML in your response, and do not clean or normalize any values (keep raw text like S+2, Terrain, Etage de villa, raw prices, and raw surface strings as they appear). Immediately call `save_raw_listings` with the extracted records, then reply with only a brief summary of how many records were saved and the output file path

fetch https://www.tecnocasa.tn/vendre/appartement/nord-est-ne/grand-tunis.html/pag-3 using your Scrapling MCP tool and extract only the raw listing fields (title/type, location, price, surface,rooms) for each listing on the page. Do not include full page HTML in your response, and do not clean or normalize any values (keep raw text like S+2, Terrain, Etage de villa, raw prices, and raw surface strings as they appear). Immediately call `save_raw_listings` with the extracted records, then reply with only a brief summary of how many records were saved and the output file path

fetch https://www.tecnocasa.tn/vendre/appartement/nord-est-ne/grand-tunis.html/pag-4 using your Scrapling MCP tool and extract only the raw listing fields (title/type, location, price, surface,rooms) for each listing on the page. Do not include full page HTML in your response, and do not clean or normalize any values (keep raw text like S+2, Terrain, Etage de villa, raw prices, and raw surface strings as they appear). Immediately call `save_raw_listings` with the extracted records, then reply with only a brief summary of how many records were saved and the output file path

fetch https://www.tecnocasa.tn/vendre/appartement/nord-est-ne/grand-tunis.html/pag-5 using your Scrapling MCP tool and extract only the raw listing fields (title/type, location, price, surface,rooms) for each listing on the page. Do not include full page HTML in your response, and do not clean or normalize any values (keep raw text like S+2, Terrain, Etage de villa, raw prices, and raw surface strings as they appear). Immediately call `save_raw_listings` with the extracted records, then reply with only a brief summary of how many records were saved and the output file path

fetch https://www.mubawab.tn/fr/sc/appartements-a-vendre:tw:74385,74555,74558,74914,74933,74949,75147,75226,75374,75695,75763,76006 using your Scrapling MCP tool and extract only the raw listing fields (title/type, location, price, surface,rooms) for each listing on the page. Do not include full page HTML in your response, and do not clean or normalize any values (keep raw text like S+2, Terrain, Etage de villa, raw prices, and raw surface strings as they appear). Immediately call `save_raw_listings` with the extracted records, then reply with only a brief summary of how many records were saved and the output file path

Fetch ONLY this URL using your Scrapling MCP tool with main_content_only=True and markdown/text extraction (do NOT fetch raw full-page HTML):
https://www.mubawab.tn/fr/sc/appartements-a-vendre:tw:74385,74555,74558,74914,74933,74949,75147,75226,75374,75695,75763,76006:p:1

Extract each listing as a raw dict with keys: title, type, location, price, surface, rooms, url (keep raw text as-is—no cleaning or normalization).
Immediately call `save_raw_listings` with the extracted list, then reply in one sentence with the saved count and file path.

Fetch ONLY this URL using your Scrapling MCP tool with main_content_only=True and markdown/text extraction (do NOT fetch raw full-page HTML):
https://www.mubawab.tn/fr/sc/appartements-a-vendre:tw:70763,74676,74885,74896,75063,75184,75477,75640,75651,75670,75671,75672,75711,75748,75781,76002,76003,76025,76026,76053,76055,95322:p:15
Extract each listing as a raw dict with keys: title, type, location, price, surface, rooms (keep raw text as-is—no cleaning or normalization).
Immediately call `save_raw_listings` with the extracted list, then reply in one sentence with the saved count and file path.

https://www.tayara.tn/listing/c/immobilier/appartements/l/ariana/?Type+de+transaction=%C3%80+Vendre&page=1

Fetch ONLY this URL using your Scrapling MCP tool with main_content_only=True and markdown/text extraction (do NOT fetch raw full-page HTML):

https://www.tayara.tn/listing/c/immobilier/appartements/l/ariana/?Type+de+transaction=%C3%80+Vendre&page=1
Extract each listing as a raw dict with keys: title, type, location, price, surface, rooms (keep raw text as-is—no cleaning or normalization).
Immediately call `save_raw_listings` with the extracted list, then reply in one sentence with the saved count and file path.

Fetch this URL using browser_fetch_once (or make_request) and extract the page content as Markdown: https://www.tayara.tn/listing/c/immobilier/appartements/l/ariana/?Type+de+transaction=%C3%80+Vendre&page=4

Extract each listing as a raw dict with keys: title, type, location, price, surface, rooms(keep raw text as-is—no cleaning or normalization). Call ONLY save_raw_listings with the extracted list (do not call any other tool or skill), then reply with the saved count and file path returned by save_raw_listings.

https://www.tayara.tn/listing/c/immobilier/appartements/l/ben-arous/?Type+de+transaction=%C3%80+Vendre&page=1

Fetch this URL using browser_fetch_once (or make_request) and extract the page content as Markdown:

https://www.tayara.tn/listing/c/immobilier/appartements/l/ben-arous/?Type+de+transaction=%C3%80+Vendre&page=1
Extract each listing as a raw dict with keys: title, type, location, price, surface, rooms(keep raw text as-is—no cleaning or normalization). Call ONLY save_raw_listings with the extracted list (do not call any other tool or skill), then reply with the saved count and file path returned by save_raw_listings.

https://www.tayara.tn/listing/c/immobilier/appartements/l/la-manouba/?Type+de+transaction=%C3%80+Vendre&page=1

Fetch this URL using browser_fetch_once (or make_request) and extract the page content as Markdown:

https://www.tayara.tn/listing/c/immobilier/appartements/l/la-manouba/?Type+de+transaction=%C3%80+Vendre&page=1
Extract each listing as a raw dict with keys: title, type, location, price, surface, rooms(keep raw text as-is—no cleaning or normalization). Call ONLY save_raw_listings with the extracted list (do not call any other tool or skill), then reply with the saved count and file path returned by save_raw_listings.

https://www.tayara.tn/listing/c/immobilier/appartements/l/ben-arous/?Type+de+transaction=%C3%80+Vendre&page=6

Fetch this URL using browser_fetch_once (or make_request) and extract the page content as Markdown:
https://www.tayara.tn/listing/c/immobilier/appartements/l/ben-arous/?Type+de+transaction=%C3%80+Vendre&page=6

Extract each listing as a raw dict with keys: title, type, location, price, surface, rooms(keep raw text as-is—no cleaning or normalization). Call ONLY save_raw_listings with the extracted list (do not call any other tool or skill), then reply with the saved count and file path returned by save_raw_listings.

https://www.tayara.tn/listing/c/immobilier/appartements/l/tunis/?Type+de+transaction=%C3%80+Vendre&page=1

Fetch this URL using browser_fetch_once (or make_request) and extract the page content as Markdown:
https://www.tayara.tn/listing/c/immobilier/appartements/l/tunis/?Type+de+transaction=%C3%80+Vendre&page=1

Extract each listing as a raw dict with keys: title, type, location, price, surface, rooms(keep raw text as-is—no cleaning or normalization). Call ONLY save_raw_listings with the extracted list (do not call any other tool or skill), then reply with the saved count and file path returned by save_raw_listings.
