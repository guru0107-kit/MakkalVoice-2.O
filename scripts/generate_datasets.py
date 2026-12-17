"""
Generate synthetic datasets for Makkal Voice 2.0 (Hackathon Track 1.3).

All records are 100% synthetic and fictional (no real citizen PII).
Outputs saved under datasets/synthetic/:
1. complaints.csv (600 synthetic civic complaints across 6 departments)
2. mixed_language_complaints.csv (140 Tamil, Tanglish, Hindi, Hinglish, Telugu complaints)
3. mixed_language.csv (alias copy of mixed_language_complaints.csv for compatibility)
4. duplicate_pairs.csv (60 intentional duplicate pairs with shared duplicate_group_id)
5. urgency_dataset.csv (600+ urgency-labeled examples with explanation & trigger phrases)
6. budget_estimates.csv (synthetic repair cost estimates per department & issue type)
7. worker_activity.csv (synthetic worker closure logs for fairness/audit prototype)
8. ward_statistics.csv (synthetic ward-level resolution metrics for fairness/audit prototype)
"""

from __future__ import annotations

import csv
import random
from pathlib import Path
from typing import Any

ROOT_DIR = Path(__file__).resolve().parent.parent
SYNTH_DIR = ROOT_DIR / "datasets" / "synthetic"

RNG = random.Random(42)

DEPARTMENTS = [
    "Water Supply",
    "Roads and Infrastructure",
    "Electricity",
    "Sanitation",
    "Public Health",
    "Police and Public Safety",
]

URGENCY_LEVELS = ["Low", "Medium", "High", "Emergency"]

WARDS = [
    {"ward": "Ward 1 - Adyar North", "area": "Adyar", "lat": 13.0067, "lng": 80.2572},
    {"ward": "Ward 2 - Anna Nagar West", "area": "Anna Nagar", "lat": 13.0850, "lng": 80.2101},
    {"ward": "Ward 3 - Mylapore East", "area": "Mylapore", "lat": 13.0368, "lng": 80.2676},
    {"ward": "Ward 4 - Tambaram Central", "area": "Tambaram", "lat": 12.9249, "lng": 80.1000},
    {"ward": "Ward 5 - Velachery South", "area": "Velachery", "lat": 12.9815, "lng": 80.2180},
    {"ward": "Ward 6 - T. Nagar Market", "area": "T. Nagar", "lat": 13.0418, "lng": 80.2341},
    {"ward": "Ward 7 - Royapuram Harbour", "area": "Royapuram", "lat": 13.1137, "lng": 80.2954},
    {"ward": "Ward 8 - Guindy Industrial", "area": "Guindy", "lat": 13.0067, "lng": 80.2206},
    {"ward": "Ward 9 - Kodambakkam", "area": "Kodambakkam", "lat": 13.0521, "lng": 80.2255},
    {"ward": "Ward 10 - Perambur", "area": "Perambur", "lat": 13.1185, "lng": 80.2330},
    {"ward": "Ward 11 - Ambattur", "area": "Ambattur", "lat": 13.1143, "lng": 80.1548},
    {"ward": "Ward 12 - Sholinganallur", "area": "Sholinganallur", "lat": 12.9010, "lng": 80.2279},
]

STREETS = [
    "Gandhi Main Road", "Bharathi Street", "Kamaraj Salai", "Nehru Cross Street",
    "Temple Tank Road", "Station Approach Road", "School Lane", "Market Avenue",
    "Lake View Street", "Canal Bank Road", "Pillaiyar Koil Street", "Bus Stand Road",
]

# Scenario templates per department & urgency. Each tuple:
# (title_pattern, desc_pattern, secondary_dept, trigger_phrases, reason, cost_min, cost_max)
SCENARIOS: dict[str, dict[str, list[tuple[str, str, str, str, str, int, int]]]] = {
    "Water Supply": {
        "Emergency": [
            (
                "Main drinking water pipeline burst flooding {street}",
                "High pressure main water pipe burst near {street} in {area}. Clean drinking water is gushing across the road, damaging the asphalt surface and flooding nearby ground floor houses.",
                "Roads and Infrastructure",
                "pipeline burst;flooding;gushing;damaging the asphalt",
                "Active main pipeline rupture causing property flooding and road erosion.",
                45000, 140000,
            ),
            (
                "Sewage mixing with drinking water tap supply in {area}",
                "Residents on {street} are getting foul smelling muddy water from metro drinking taps since morning. Children and elderly face severe waterborne illness risk.",
                "Public Health",
                "sewage mixing;foul smelling;waterborne illness risk",
                "Potable water contamination poses immediate public health hazard.",
                30000, 95000,
            ),
            (
                "Overhead water tank valve rupture near {street}",
                "The municipal overhead tank outlet valve broke near {street}, {area}, causing heavy flooding and total water cut-off to 200 homes.",
                "None",
                "valve rupture;heavy flooding;total water cut-off",
                "Major supply failure affecting hundreds of households simultaneously.",
                55000, 160000,
            ),
        ],
        "High": [
            (
                "Water pipe leak eroding road near {street}",
                "An underground water supply pipe leakage on {street} in {area} has been wasting water for 4 days and is slowly breaking the road surface into a deep pit.",
                "Roads and Infrastructure",
                "pipe leakage;wasting water;breaking the road",
                "Ongoing pipe leak causing infrastructure damage and water loss.",
                18000, 52000,
            ),
            (
                "No municipal water supply for 5 days in {area}",
                "Houses along {street}, {area} have received zero tap water for five consecutive days. Families are forced to buy private water tankers daily.",
                "None",
                "no municipal water;five consecutive days;zero tap water",
                "Prolonged essential drinking water disruption affecting daily life.",
                12000, 38000,
            ),
        ],
        "Medium": [
            (
                "Low water pressure in morning hours on {street}",
                "Drinking water pressure is very low on {street} in {area}. Water barely reaches first floor tanks during the 6 AM supply slot.",
                "None",
                "low water pressure;barely reaches",
                "Service quality degradation requiring valve inspection.",
                6000, 18000,
            ),
            (
                "Damaged public handpump and leaking tap at {street}",
                "The public water tap near {street} bus stop in {area} has a broken washer and drips continuously all day.",
                "None",
                "leaking tap;broken washer",
                "Moderate water wastage needing routine plumbing repair.",
                3500, 9500,
            ),
        ],
        "Low": [
            (
                "Request to clean public water sump cover near {street}",
                "The inspection cover of the street water sump at {street}, {area} is rusty and needs repainting and latch tightening.",
                "None",
                "rusty;needs repainting",
                "Preventive maintenance request with no immediate supply impact.",
                2000, 6000,
            ),
            (
                "Water meter box lid missing outside {street}",
                "Plastic lid of the roadside water meter chamber on {street} in {area} is missing; meter is working fine.",
                "None",
                "lid missing;working fine",
                "Minor civic hardware replacement request.",
                1500, 4000,
            ),
        ],
    },
    "Roads and Infrastructure": {
        "Emergency": [
            (
                "Road cave-in and deep sinkhole on {street}",
                "A large portion of {street} in {area} caved in this morning creating a 5-foot sinkhole right next to the school bus route. Vehicles risk falling in.",
                "Police and Public Safety",
                "road cave-in;deep sinkhole;vehicles risk falling",
                "Severe structural collapse posing immediate danger to commuters.",
                90000, 250000,
            ),
            (
                "Bridge railing collapsed over canal at {street}",
                "Guardrail on the small bridge at {street}, {area} collapsed after heavy rain, leaving a steep drop unprotected for two-wheelers and pedestrians.",
                "Police and Public Safety",
                "railing collapsed;steep drop unprotected",
                "Critical pedestrian and traffic safety failure on bridge.",
                75000, 190000,
            ),
        ],
        "High": [
            (
                "Huge potholes causing bike accidents on {street}",
                "Multiple deep potholes near {street} junction in {area} have caused three two-wheeler skids this week. Rainwater hides the depth of the craters.",
                "Water Supply",
                "deep potholes;bike accidents;skids",
                "Active road hazard causing frequent commuter injuries.",
                28000, 80000,
            ),
            (
                "Stormwater drain slab broken on main road in {area}",
                "Concrete slab covering the roadside stormwater drain on {street} has cracked and tilted, trapping vehicle tyres and blocking traffic.",
                "Sanitation",
                "drain slab broken;trapping vehicle tyres",
                "Dangerous roadway obstruction requiring urgent slab replacement.",
                20000, 55000,
            ),
        ],
        "Medium": [
            (
                "Uneven footpath tiles along {street}",
                "Paver blocks on the pedestrian walkway in {street}, {area} have come loose making walking difficult for senior citizens.",
                "None",
                "uneven footpath;loose paver blocks",
                "Pedestrian accessibility issue needing scheduled repair.",
                10000, 28000,
            ),
            (
                "Faded speed breaker markings near {street} school",
                "White paint on the speed hump outside the primary school on {street}, {area} has completely worn off, causing sudden braking.",
                "Police and Public Safety",
                "faded speed breaker;sudden braking",
                "Moderate traffic calming maintenance issue.",
                4500, 12000,
            ),
        ],
        "Low": [
            (
                "Request for street name signboard on {street}",
                "The rusted street name board at the corner of {street} in {area} is illegible and needs a fresh signboard.",
                "None",
                "street name signboard;illegible",
                "Low-urgency signage improvement request.",
                2500, 7000,
            ),
            (
                "Minor kerbstone chipping near {street} park",
                "A small section of the concrete kerbstone near {street}, {area} park entrance is chipped and looks untidy.",
                "None",
                "minor kerbstone chipping",
                "Cosmetic civil repair with no safety impact.",
                2000, 5500,
            ),
        ],
    },
    "Electricity": {
        "Emergency": [
            (
                "Live snapped electric wire sparking on {street}",
                "An overhead power cable snapped and fell onto the wet road at {street}, {area}. It is sparking continuously and people cannot cross safely.",
                "Police and Public Safety",
                "live snapped electric wire;sparking continuously;wet road",
                "Immediate electrocution hazard requiring emergency power cut and crew.",
                25000, 75000,
            ),
            (
                "Transformer catching fire and smoking in {area}",
                "The distribution transformer on {street}, {area} emitted loud blasts and thick black smoke with sparks falling near parked bikes.",
                "Police and Public Safety",
                "transformer catching fire;loud blasts;sparks",
                "Active electrical fire hazard near residential buildings.",
                85000, 220000,
            ),
        ],
        "High": [
            (
                "Leaning electric pole about to fall on {street}",
                "A rusted electricity pole near {street} in {area} is tilted dangerously at 30 degrees after soil erosion from a water leak.",
                "Roads and Infrastructure",
                "leaning electric pole;tilted dangerously;about to fall",
                "High structural collapse and live-wire hazard.",
                32000, 85000,
            ),
            (
                "Frequent power outage and voltage fluctuation in {area}",
                "Power cuts every two hours and severe high-voltage spikes on {street} have damaged refrigerators and medical nebulizers.",
                "Public Health",
                "frequent power outage;voltage spikes",
                "Severe grid instability affecting essential household and health devices.",
                18000, 50000,
            ),
        ],
        "Medium": [
            (
                "Five streetlights not working on {street}",
                "LED streetlights from pole 12 to 16 on {street}, {area} have been off for a week, leaving the stretch dark after 7 PM.",
                "Police and Public Safety",
                "streetlights not working;dark after 7 PM",
                "Night visibility issue increasing safety concerns.",
                7000, 19000,
            ),
            (
                "Open junction box cover on footpath at {street}",
                "The metal door of the street feeder pillar box on {street}, {area} is hanging open exposing wires.",
                "None",
                "open junction box;exposing wires",
                "Maintenance hazard needing timely electrical enclosure repair.",
                5000, 14000,
            ),
        ],
        "Low": [
            (
                "Tree branches touching low service wire on {street}",
                "Overgrown avenue tree branches are brushing against insulated cable lines near {street}, {area}; needs scheduled trimming.",
                "None",
                "tree branches touching;scheduled trimming",
                "Preventive line-clearance maintenance request.",
                2500, 7500,
            ),
            (
                "Flickering single streetlight at {street} corner",
                "One lamp near house 42 on {street}, {area} flickers intermittently at night.",
                "None",
                "flickering single streetlight",
                "Minor single-fixture maintenance issue.",
                1800, 4500,
            ),
        ],
    },
    "Sanitation": {
        "Emergency": [
            (
                "Raw sewage overflowing into houses on {street}",
                "Blocked underground sewer line has caused raw sewage to back up and enter ground floor homes on {street} in {area}, creating toxic stench.",
                "Public Health",
                "raw sewage overflowing;enter ground floor homes;toxic stench",
                "Severe sanitation and biohazard exposure inside residences.",
                35000, 95000,
            ),
            (
                "Medical and chemical waste dumped illegally near {street}",
                "Someone dumped hospital syringes, bloodied bandages and rotting waste beside the school wall on {street}, {area}.",
                "Public Health",
                "medical and chemical waste;hospital syringes;school wall",
                "Hazardous bio-medical waste in public space near children.",
                25000, 70000,
            ),
        ],
        "High": [
            (
                "Overflowing garbage bin rotting for 6 days on {street}",
                "Community compactor bin at {street}, {area} has not been cleared for six days. Stray dogs scatter waste across the road blocking drainage.",
                "Public Health",
                "overflowing garbage;not been cleared;blocking drainage",
                "Major waste accumulation causing disease vector breeding and road obstruction.",
                12000, 32000,
            ),
            (
                "Choked stormwater canal emitting foul odor in {area}",
                "Plastic waste and silt completely clogged the open drain near {street}, {area}, turning it into stagnant black water.",
                "Water Supply",
                "clogged the open drain;stagnant black water",
                "Blocked drainage creating flood and mosquito risk.",
                18000, 48000,
            ),
        ],
        "Medium": [
            (
                "Door-to-door waste collection irregular on {street}",
                "Sanitation cart skipped {street} in {area} three times this week, leaving segregated waste bags piled at gates.",
                "None",
                "skipped;waste collection irregular",
                "Operational collection schedule gap needing supervisor review.",
                4000, 12000,
            ),
            (
                "Public toilet tap and flush broken near {street}",
                "The community toilet block near {street} market in {area} needs plumbing repair and daily disinfectant cleaning.",
                "Water Supply",
                "public toilet;flush broken;cleaning",
                "Moderate civic hygiene maintenance issue.",
                6500, 18000,
            ),
        ],
        "Low": [
            (
                "Request extra dry-waste bin near {street} park",
                "Morning walkers on {street}, {area} request a small blue dry-waste bin near the park bench.",
                "None",
                "request extra dry-waste bin",
                "Routine civic amenity enhancement.",
                2500, 6000,
            ),
            (
                "Dry leaves pile waiting pickup on {street}",
                "Swept dry leaves have been stacked neatly at the end of {street}, {area} awaiting tractor pickup.",
                "None",
                "dry leaves pile;awaiting tractor pickup",
                "Low-urgency routine clearance.",
                1500, 4000,
            ),
        ],
    },
    "Public Health": {
        "Emergency": [
            (
                "Suspected dengue outbreak and stagnant water in {area}",
                "Five families on {street} in {area} tested positive for dengue fever this week. Huge stagnant construction pit nearby is breeding mosquitoes rapidly.",
                "Sanitation",
                "dengue outbreak;tested positive;breeding mosquitoes",
                "Active vector-borne disease cluster requiring immediate fogging and medical camp.",
                40000, 120000,
            ),
            (
                "Dead animal carcass decomposing near drinking well on {street}",
                "A dead stray cattle carcass has been lying near the public water source on {street}, {area} causing unbearable stench and contamination risk.",
                "Sanitation",
                "decomposing;drinking well;contamination risk",
                "Urgent biological contamination hazard near water and housing.",
                15000, 40000,
            ),
        ],
        "High": [
            (
                "Heavy mosquito menace around {street} school",
                "Severe mosquito swarm around {street}, {area} due to open sewage channel; students are falling ill with viral fever.",
                "Sanitation",
                "mosquito swarm;falling ill;viral fever",
                "High vector-borne illness risk affecting school children.",
                14000, 38000,
            ),
            (
                "Spoiled food and unhygienic meat stall near {street}",
                "Roadside food stalls on {street}, {area} are selling uncovered food next to open drains causing food poisoning cases.",
                "Police and Public Safety",
                "food poisoning;unhygienic;open drains",
                "Food safety violation impacting community health.",
                10000, 28000,
            ),
        ],
        "Medium": [
            (
                "Primary health clinic short of rabies vaccines in {area}",
                "Residents visiting the urban health centre near {street}, {area} were told anti-rabies stock is awaiting replenishment.",
                "None",
                "short of rabies vaccines;awaiting replenishment",
                "Important clinic supply replenishment issue.",
                15000, 35000,
            ),
            (
                "Stray dog bite incidents increasing on {street}",
                "Aggressive stray dog pack near {street} market in {area} chased pedestrians; residents request ABC vaccination and sterilization drive.",
                "None",
                "stray dog bite;vaccination and sterilization",
                "Public health animal-control intervention needed.",
                9000, 24000,
            ),
        ],
        "Low": [
            (
                "Request health awareness camp on {street}",
                "Community association on {street}, {area} requests a monthly blood pressure and diabetes screening camp.",
                "None",
                "health awareness camp;screening",
                "Preventive community health outreach request.",
                5000, 14000,
            ),
            (
                "Mosquito fogging schedule notice needed in {area}",
                "Residents on {street} request advance SMS or notice board schedule for routine monthly fogging.",
                "None",
                "fogging schedule notice",
                "Informational health service request.",
                1000, 3000,
            ),
        ],
    },
    "Police and Public Safety": {
        "Emergency": [
            (
                "Hit-and-run accident hazard and broken barrier at {street}",
                "Speeding trucks broke the pedestrian barrier at {street} junction in {area} tonight; heavy traffic is dangerously close to pedestrians with no police patrol.",
                "Roads and Infrastructure",
                "hit-and-run;speeding trucks;no police patrol",
                "Acute traffic fatality risk requiring immediate traffic police deployment.",
                30000, 90000,
            ),
            (
                "Armed chain snatching and street violence near {street}",
                "Two chain-snatching incidents and late-night intimidation happened near {street} dark stretch in {area}. Immediate police beat patrol required.",
                "Electricity",
                "chain snatching;street violence;immediate police beat",
                "Active violent crime threat to public safety.",
                20000, 60000,
            ),
        ],
        "High": [
            (
                "Illegal liquor sale and late night nuisance on {street}",
                "Anti-social groups gather behind the abandoned shed on {street}, {area} every night causing harassment to women commuters.",
                "None",
                "harassment to women;late night nuisance",
                "Serious public order and women safety concern.",
                12000, 30000,
            ),
            (
                "Traffic signal malfunctioning at busy {street} crossroad",
                "Main 4-way traffic signal at {street}, {area} has been dead since morning causing near-collisions among buses and ambulances.",
                "Electricity",
                "traffic signal malfunctioning;near-collisions",
                "Major intersection safety failure requiring traffic constable and repair.",
                18000, 45000,
            ),
        ],
        "Medium": [
            (
                "Illegal parking blocking fire exit lane on {street}",
                "Commercial vans double-park along narrow {street} in {area}, blocking emergency ambulance and fire truck access.",
                "Roads and Infrastructure",
                "illegal parking;blocking emergency",
                "Traffic enforcement needed to keep emergency lane clear.",
                4500, 14000,
            ),
            (
                "Non-functional CCTV camera at {street} bus stop",
                "The public safety CCTV pole camera at {street}, {area} bus stand appears disconnected and tilted downward.",
                "Electricity",
                "non-functional CCTV;bus stop",
                "Surveillance maintenance required for commuter safety.",
                8000, 22000,
            ),
        ],
        "Low": [
            (
                "Loudspeaker noise past 10 PM near {street}",
                "Event organizers near {street}, {area} played loud music slightly past 10:30 PM on weekend.",
                "None",
                "loudspeaker noise;past 10 PM",
                "Routine noise ordinance reminder request.",
                1500, 4000,
            ),
            (
                "Request reflective cones near {street} school gate",
                "Parents at {street}, {area} school request temporary traffic cones during 8:30 AM drop-off.",
                "Roads and Infrastructure",
                "reflective cones;school gate",
                "Preventive school-zone traffic management request.",
                3000, 8000,
            ),
        ],
    },
}

MIXED_LANGUAGE_BANK: list[dict[str, str]] = [
    # Tamil native script
    {"lang": "ta", "dept": "Water Supply", "sec": "Roads and Infrastructure", "urg": "High",
     "title": "குடிநீர் குழாய் உடைந்து சாலை சேதமடைந்துள்ளது",
     "desc": "அடையாறு காந்தி மெயின் ரோட்டில் குடிநீர் குழாய் உடைந்து தண்ணீர் வீணாகிறது. சாலை முழுவதும் குழியாக மாறி வருகிறது."},
    {"lang": "ta", "dept": "Water Supply", "sec": "Public Health", "urg": "Emergency",
     "title": "குடிநீரில் கழிவுநீர் கலக்கிறது உடனடி நடவடிக்கை தேவை",
     "desc": "அண்ணா நகர் 3வது தெருவில் குழாய் தண்ணீரில் சாக்கடை நீர் கலந்து துர்நாற்றம் வீசுகிறது. குழந்தைகளுக்கு காய்ச்சல் பரவும் அபாயம் உள்ளது."},
    {"lang": "ta", "dept": "Roads and Infrastructure", "sec": "Police and Public Safety", "urg": "High",
     "title": "பெரிய பள்ளங்களால் இருசக்கர வாகன விபத்து",
     "desc": "மயிலாப்பூர் கோவில் தெருவில் பெரிய சாலை பள்ளங்கள் உள்ளன. மழை நீர் தேங்கி விபத்துகள் அடிக்கடி நடக்கின்றன."},
    {"lang": "ta", "dept": "Electricity", "sec": "Police and Public Safety", "urg": "Emergency",
     "title": "மின்கம்பி அறுந்து சாலையில் விழுந்து தீப்பொறி வருகிறது",
     "desc": "தாம்பரம் பஸ் ஸ்டாண்ட் அருகே மின்கம்பி அறுந்து ஈரமான சாலையில் தீப்பொறி பறக்கிறது. உடனே மின்சாரம் துண்டித்து சரிசெய்யவும்."},
    {"lang": "ta", "dept": "Sanitation", "sec": "Public Health", "urg": "High",
     "title": "குப்பை தொட்டி நிரம்பி 5 நாட்களாக அள்ளப்படவில்லை",
     "desc": "வேளச்சேரி மார்க்கெட் அருகில் குப்பை தொட்டி வழிந்து துர்நாற்றம் வீசுகிறது. கொசு தொல்லை அதிகமாக உள்ளது."},
    {"lang": "ta", "dept": "Public Health", "sec": "Sanitation", "urg": "Emergency",
     "title": "டெங்கு காய்ச்சல் பரவல் தேங்கிய நீரை அகற்றவும்",
     "desc": "கொடம்பாக்கம் பள்ளி அருகே மழைநீர் தேங்கி கொசு உற்பத்தி ஆகிறது. நான்கு பேருக்கு டெங்கு காய்ச்சல் வந்துள்ளது."},
    {"lang": "ta", "dept": "Police and Public Safety", "sec": "Electricity", "urg": "High",
     "title": "தெருவிளக்கு இல்லாததால் இரவில் பாதுகாப்பு இல்லை",
     "desc": "ராயபுரம் ஹார்பர் ரோட்டில் தெருவிளக்குகள் எரியவில்லை. இரவில் பெண்கள் நடமாட பயமாக உள்ளது, போலீஸ் ரோந்து தேவை."},
    {"lang": "ta", "dept": "Roads and Infrastructure", "sec": "None", "urg": "Medium",
     "title": "நடைபாதை கற்கள் பெயர்ந்து முதியவர்களுக்கு சிரமம்",
     "desc": "தி.நகர் மார்க்கெட் தெருவில் நடைபாதை ஓடுகள் உடைந்துள்ளன. நடப்பதற்கு மிகவும் கஷ்டமாக இருக்கிறது."},
    {"lang": "ta", "dept": "Electricity", "sec": "None", "urg": "Low",
     "title": "மரக்கிளைகள் மின்சார கம்பியில் உரசுகின்றன",
     "desc": "பெரம்பூர் ஸ்கூல் தெருவில் மரக்கிளைகள் கம்பியில் படுகின்றன. கிளைகளை வெட்டிவிடவும்."},
    {"lang": "ta", "dept": "Sanitation", "sec": "None", "urg": "Low",
     "title": "காய்ந்த இலை குப்பைகளை அள்ள வேண்டும்",
     "desc": "அம்பத்தூர் பூங்கா அருகே பெருக்கி வைத்த இலைகள் அள்ளப்படாமல் உள்ளன."},

    # Tamil-English mixed (Tanglish)
    {"lang": "ta-en", "dept": "Water Supply", "sec": "Roads and Infrastructure", "urg": "High",
     "title": "Water pipe leak aagi road full-a damage aaguthu",
     "desc": "Anna Nagar main road la 3 days ah drinking water pipe leekage iruku. Thanni road la oodi asphalt ellam pothole aayiduchu."},
    {"lang": "ta-en", "dept": "Water Supply", "sec": "None", "urg": "High",
     "title": "Metro thanni 4 days ah varala romba kashtam",
     "desc": "Velachery south street la four days ah water supply illa. Lorry thanni vaangi use panna vendiyatha iruku sir."},
    {"lang": "ta-en", "dept": "Water Supply", "sec": "Public Health", "urg": "Emergency",
     "title": "Drinking water la drainage smell varuthu urgent help",
     "desc": "Mylapore tank road la tap water romba dirty ah black colour la varuthu. Pasanga ku stomach problem varuthu immediately check pannunga."},
    {"lang": "ta-en", "dept": "Roads and Infrastructure", "sec": "Police and Public Safety", "urg": "Emergency",
     "title": "Road center la periya sinkhole collapse aayiduchu",
     "desc": "Tambaram bus stand pakathula road sudden ah ulla pochu, romba deep pit iruku. Night la bike vizhunthu accident aagum danger."},
    {"lang": "ta-en", "dept": "Roads and Infrastructure", "sec": "None", "urg": "Medium",
     "title": "Street full ah potholes rain water nikuthu",
     "desc": "Kodambakkam station road la niraya pallam iruku, office poravanga bike skid aaguthu. Patch work pannunga please."},
    {"lang": "ta-en", "dept": "Electricity", "sec": "Police and Public Safety", "urg": "Emergency",
     "title": "Current wire cut aagi road la spark aaguthu",
     "desc": "Guindy industrial estate gate kitta live EB wire arunthu vizhunthu spark varuthu. Romba bayama iruku immediate EB team anupunga."},
    {"lang": "ta-en", "dept": "Electricity", "sec": "None", "urg": "Medium",
     "title": "Street light 1 week ah eriyala full dark",
     "desc": "Adyar canal street la 6 streetlight work aagala. Evening 6:30 ku mela total dark ah iruku sir."},
    {"lang": "ta-en", "dept": "Sanitation", "sec": "Public Health", "urg": "High",
     "title": "Kuppai thotti overflow aagi smell thaangala",
     "desc": "T Nagar market corner la garbage bin 5 days ah clear pannala. Full naatham and kosu thollai romba adhigam."},
    {"lang": "ta-en", "dept": "Sanitation", "sec": "Roads and Infrastructure", "urg": "Emergency",
     "title": "Drainage block aagi veetukulla sewage thanni varuthu",
     "desc": "Perambur cross street la drainage overflow aagi ground floor veetukulla bad water vandhuduchu. Urgent cleaning machine anupunga."},
    {"lang": "ta-en", "dept": "Public Health", "sec": "Sanitation", "urg": "High",
     "title": "Kosu thollai romba jasthi dengue fear iruku",
     "desc": "Sholinganallur lake road la stagnant water nala evening time la kosu kadikuthu, fogging machine podunga please."},
    {"lang": "ta-en", "dept": "Police and Public Safety", "sec": "Electricity", "urg": "High",
     "title": "Night time la chain snatching and traffic signal issue",
     "desc": "Royapuram junction la traffic signal work aagala and night patrol police illa. Ladies safety ku police beat podunga."},
    {"lang": "ta-en", "dept": "Police and Public Safety", "sec": "None", "urg": "Medium",
     "title": "Lorry illegal parking nala road block aaguthu",
     "desc": "Ambattur school lane la heavy vehicles double park panranga. Ambulance kooda poga mudiyala."},

    # Hindi & Hinglish
    {"lang": "hi", "dept": "Water Supply", "sec": "Roads and Infrastructure", "urg": "High",
     "title": "पानी की पाइपलाइन फटने से सड़क टूट रही है",
     "desc": "मुख्य मार्ग पर पीने के पानी की पाइप चार दिन से लीक हो रही है और सड़क पर बड़ा गड्ढा बन गया है।"},
    {"lang": "hi", "dept": "Electricity", "sec": "Police and Public Safety", "urg": "Emergency",
     "title": "बिजली का तार टूटकर सड़क पर गिरा है करंट का खतरा",
     "desc": "बाजार चौक के पास बिजली का लाइव तार टूटकर गिर गया है और चिंगारी निकल रही है। तुरंत बिजली बंद करें।"},
    {"lang": "hi", "dept": "Sanitation", "sec": "Public Health", "urg": "High",
     "title": "कचरा कई दिनों से नहीं उठा बदबू और मच्छर फैले हैं",
     "desc": "कॉलोनी के गेट पर कूड़ादान भरा पड़ा है। बदबू से सांस लेना मुश्किल है और बीमारी का खतरा है।"},
    {"lang": "hi", "dept": "Roads and Infrastructure", "sec": "None", "urg": "Medium",
     "title": "सड़क पर गहरे गड्ढों से यातायात जाम",
     "desc": "स्कूल के बाहर सड़क पूरी तरह उखड़ गई है जिससे रोज दोपहिया वाहन फिसल रहे हैं।"},
    {"lang": "hi", "dept": "Public Health", "sec": "Sanitation", "urg": "Emergency",
     "title": "गंदे पानी से डेंगू और मलेरिया के मामले बढ़ रहे हैं",
     "desc": "मोहल्ले में रुके हुए पानी से डेंगू फैल रहा है। तुरंत फॉगिंग और स्वास्थ्य जांच शिविर लगाएं।"},
    {"lang": "hi", "dept": "Police and Public Safety", "sec": "None", "urg": "High",
     "title": "रात में पुलिस गश्त न होने से चोरी की घटनाएं बढ़ीं",
     "desc": "स्टेशन रोड पर रात को स्ट्रीट लाइट खराब है और संदिग्ध लोग घूमते रहते हैं।"},
    {"lang": "hi-en", "dept": "Water Supply", "sec": "None", "urg": "High",
     "title": "Paani ki supply 4 din se band hai bahut dikkat hai",
     "desc": "Colony me nal me bilkul paani nahi aa raha hai, tanker mangwana pad raha hai."},
    {"lang": "hi-en", "dept": "Electricity", "sec": "None", "urg": "Medium",
     "title": "Street light kharab hai raat ko pura andhera rehta hai",
     "desc": "Market road par 5 pole ki light band hai, chalne me risk rehta hai."},

    # Telugu
    {"lang": "te", "dept": "Water Supply", "sec": "Roads and Infrastructure", "urg": "High",
     "title": "త్రాగునీటి పైపు పగిలి రోడ్డు పాడవుతోంది",
     "desc": "మెయిన్ రోడ్డులో మంచి నీటి పైపు లీక్ అయి రోడ్డు అంతా గుంతలు పడుతోంది. వెంటనే రిపేర్ చేయండి."},
    {"lang": "te", "dept": "Electricity", "sec": "Police and Public Safety", "urg": "Emergency",
     "title": "కరెంటు తీగ తెగి రోడ్డుపై పడింది ప్రమాదం",
     "desc": "బస్టాండ్ వద్ద కరెంటు వైరు తెగి పడి మంటలు వస్తున్నాయి. వెంటనే విద్యుత్ సిబ్బందిని పంపండి."},
    {"lang": "te", "dept": "Sanitation", "sec": "Public Health", "urg": "High",
     "title": "చెత్త కుప్పలు పేరుకుపోయి దుర్వాసన వస్తోంది",
     "desc": "వార్డు వీధిలో వారం రోజులుగా చెత్త ఎత్తలేదు. దోమలు ఎక్కువై జ్వరాలు వస్తున్నాయి."},
    {"lang": "te", "dept": "Roads and Infrastructure", "sec": "None", "urg": "Medium",
     "title": "రోడ్డుపై పెద్ద గుంతల వల్ల వాహనాలకు ఇబ్బంది",
     "desc": "పాఠశాల వీధిలో రోడ్డు గుంతలు పడి బైకులు జారిపడుతున్నాయి. త్వరగా మరమ్మతు చేయండి."},
    {"lang": "te", "dept": "Public Health", "sec": "Sanitation", "urg": "Emergency",
     "title": "డెంగ్యూ జ్వరాలు పెరుగుతున్నాయి ఫాగింగ్ చేయండి",
     "desc": "నిలిచిపోయిన నీటి వల్ల దోమలు పెరిగి డెంగ్యూ కేసులు నమోదవుతున్నాయి. తక్షణమే ఫాగింగ్ అవసరం."},
    {"lang": "te", "dept": "Police and Public Safety", "sec": "None", "urg": "High",
     "title": "రాత్రి వేళ పోలీసు పెట్రోలింగ్ పెంచండి",
     "desc": "రైల్వే స్టేషన్ రోడ్డులో రాత్రి సమయంలో భద్రత లేదు, దొంగతనాలు జరుగుతున్నాయి."},
]

DUPLICATE_BASES: list[dict[str, str]] = [
    {
        "dept": "Water Supply", "urg": "High", "lang": "en+ta-en",
        "t1": "Major drinking water pipe leak on Gandhi Main Road damaging the asphalt road surface",
        "t2": "Gandhi Main Road la water pipe udainju thanni oodi road damage aaguthu urgent fix pannunga",
    },
    {
        "dept": "Electricity", "urg": "Emergency", "lang": "en",
        "t1": "Live snapped overhead electrical wire sparking near Anna Nagar bus stop after storm",
        "t2": "Broken power line hanging and throwing sparks outside Anna Nagar bus stand on wet pavement",
    },
    {
        "dept": "Roads and Infrastructure", "urg": "High", "lang": "en",
        "t1": "Deep potholes at Mylapore Temple Tank junction causing multiple two-wheeler skids",
        "t2": "Huge craters on Temple Tank road in Mylapore leading to bike accidents every evening",
    },
    {
        "dept": "Sanitation", "urg": "High", "lang": "en+ta",
        "t1": "Overflowing garbage dumpster at T. Nagar Market uncollected for six days",
        "t2": "தி.நகர் மார்க்கெட் குப்பை தொட்டி 6 நாட்களாக அள்ளப்படாமல் வழிந்து நாற்றம் வீசுகிறது",
    },
    {
        "dept": "Public Health", "urg": "Emergency", "lang": "en",
        "t1": "Stagnant water pit near Velachery school causing dengue cases among children",
        "t2": "Dengue outbreak reported around Velachery primary school due to mosquito breeding in stagnant pit",
    },
    {
        "dept": "Police and Public Safety", "urg": "High", "lang": "en",
        "t1": "Traffic signal completely dead at Guindy Industrial crossroad causing near collisions",
        "t2": "Four-way traffic light not working at Guindy Industrial junction, vehicles clashing",
    },
    {
        "dept": "Water Supply", "urg": "Emergency", "lang": "en",
        "t1": "Sewage water mixing into potable tap supply along Kamaraj Salai houses",
        "t2": "Foul smelling muddy sewage coming out of drinking water taps on Kamaraj Salai",
    },
    {
        "dept": "Sanitation", "urg": "Emergency", "lang": "en+ta-en",
        "t1": "Blocked underground sewer overflowing into ground floor homes on School Lane",
        "t2": "School Lane la drainage block aagi veetukulla sewage thanni enter aaguthu urgent clean pannunga",
    },
    {
        "dept": "Electricity", "urg": "Medium", "lang": "en",
        "t1": "Five street lamps not working on Lake View Street leaving road pitch dark",
        "t2": "Streetlights out from pole 12 to 16 along Lake View Street after 7 PM",
    },
    {
        "dept": "Roads and Infrastructure", "urg": "Emergency", "lang": "en",
        "t1": "Road caved in creating a five-foot sinkhole near Tambaram Station Approach Road",
        "t2": "Sudden deep sinkhole collapse on Station Approach Road in Tambaram endangering buses",
    },
]

TYPO_REPLACEMENTS = [
    ("leakage", "leekage"),
    ("potholes", "pothols"),
    ("garbage", "garbag"),
    ("electricity", "electrcity"),
    ("drainage", "drinage"),
    ("mosquito", "mosqito"),
    ("broken", "brokn"),
    ("urgent", "urgnt"),
]


def maybe_add_typos(text: str, prob: float = 0.22) -> str:
    if RNG.random() > prob:
        return text
    out = text
    for src, dst in TYPO_REPLACEMENTS:
        if src in out and RNG.random() < 0.5:
            out = out.replace(src, dst, 1)
    return out


def generate_complaints_and_urgency() -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    complaints: list[dict[str, Any]] = []
    urgency_rows: list[dict[str, Any]] = []
    cid = 1

    # Generate 480 structured English/noisy civic complaints balanced across 6 depts x 4 urgencies (20 each = 480)
    for dept in DEPARTMENTS:
        for urg in URGENCY_LEVELS:
            templates = SCENARIOS[dept][urg]
            for i in range(20):
                tpl = templates[i % len(templates)]
                ward_info = WARDS[(cid + i) % len(WARDS)]
                street = STREETS[(cid * 3 + i) % len(STREETS)]
                title = tpl[0].format(street=street, area=ward_info["area"])
                desc = tpl[1].format(street=street, area=ward_info["area"])
                desc = maybe_add_typos(desc, prob=0.25)

                # Assign shared duplicate group IDs to ~15% of complaints so duplicate pairs cluster naturally
                dup_gid = f"DUP-SYN-{(cid // 2):04d}" if i in (0, 1) else f"GRP-{cid:04d}"
                if i == 1:
                    # Slight paraphrase of i==0 in same ward/street
                    prev = complaints[-1]
                    ward_info = next(w for w in WARDS if w["ward"] == prev["ward"])
                    title = f"Repeated report: {tpl[0].format(street=prev['street'], area=ward_info['area'])}"
                    desc = f"Citizens also facing {tpl[1].format(street=prev['street'], area=ward_info['area'])}"

                days_pending = (
                    RNG.randint(0, 3) if urg == "Emergency"
                    else RNG.randint(1, 8) if urg == "High"
                    else RNG.randint(3, 18) if urg == "Medium"
                    else RNG.randint(5, 30)
                )
                est_cost = RNG.randint(tpl[5], tpl[6])
                lat = round(ward_info["lat"] + RNG.uniform(-0.008, 0.008), 6)
                lng = round(ward_info["lng"] + RNG.uniform(-0.008, 0.008), 6)

                comp_id = f"MV-{cid:05d}"
                row = {
                    "complaint_id": comp_id,
                    "title": title,
                    "description": desc,
                    "department": dept,
                    "secondary_department": tpl[2],
                    "urgency": urg,
                    "area": ward_info["area"],
                    "ward": ward_info["ward"],
                    "street": street,
                    "language": "en",
                    "days_pending": days_pending,
                    "estimated_repair_cost": est_cost,
                    "latitude": lat,
                    "longitude": lng,
                    "duplicate_group_id": dup_gid,
                }
                complaints.append(row)
                urgency_rows.append({
                    "complaint_id": comp_id,
                    "text": f"{title}. {desc}",
                    "department": dept,
                    "urgency": urg,
                    "trigger_phrases": tpl[3],
                    "urgency_reason": tpl[4],
                    "language": "en",
                    "duplicate_group_id": dup_gid,
                })
                cid += 1

    # Add 120 multilingual complaints (replicated across wards with realistic variations from MIXED_LANGUAGE_BANK)
    mixed_rows: list[dict[str, Any]] = []
    for idx in range(140):
        base = MIXED_LANGUAGE_BANK[idx % len(MIXED_LANGUAGE_BANK)]
        ward_info = WARDS[(idx * 5) % len(WARDS)]
        variant_tag = "" if idx < len(MIXED_LANGUAGE_BANK) else f" ({ward_info['area']} sector {(idx % 4) + 1})"
        comp_id = f"MV-{cid:05d}"
        dup_gid = f"GRP-MIX-{idx:04d}"
        title = f"{base['title']}{variant_tag}"
        desc = f"{base['desc']} [Area: {ward_info['area']}]"
        est_cost = RNG.randint(8000, 95000)
        days_pending = RNG.randint(1, 14)

        mixed_row = {
            "complaint_id": comp_id,
            "title": title,
            "description": desc,
            "department": base["dept"],
            "secondary_department": base["sec"],
            "urgency": base["urg"],
            "area": ward_info["area"],
            "ward": ward_info["ward"],
            "street": STREETS[idx % len(STREETS)],
            "language": base["lang"],
            "days_pending": days_pending,
            "estimated_repair_cost": est_cost,
            "latitude": round(ward_info["lat"] + RNG.uniform(-0.006, 0.006), 6),
            "longitude": round(ward_info["lng"] + RNG.uniform(-0.006, 0.006), 6),
            "duplicate_group_id": dup_gid,
        }
        mixed_rows.append(mixed_row)
        if idx < 120:
            complaints.append(mixed_row)
            urgency_rows.append({
                "complaint_id": comp_id,
                "text": f"{title}. {desc}",
                "department": base["dept"],
                "urgency": base["urg"],
                "trigger_phrases": "multilingual civic urgency markers",
                "urgency_reason": f"Assigned {base['urg']} based on {base['dept']} risk context in {base['lang']} text.",
                "language": base["lang"],
                "duplicate_group_id": dup_gid,
            })
            cid += 1

    return complaints, urgency_rows, mixed_rows


def generate_duplicate_pairs() -> list[dict[str, Any]]:
    pairs: list[dict[str, Any]] = []
    prefixes = [
        "Urgent citizen report:",
        "Ward resident alert:",
        "Please look into this:",
        "Repeated issue:",
        "Morning complaint:",
        "Evening alert:",
    ]
    for i in range(60):
        base = DUPLICATE_BASES[i % len(DUPLICATE_BASES)]
        ward_info = WARDS[i % len(WARDS)]
        group_id = f"DUP-{i + 1:04d}"
        pref1 = prefixes[i % len(prefixes)]
        pref2 = prefixes[(i + 2) % len(prefixes)]
        t1 = f"{pref1} {base['t1']} ({ward_info['area']})"
        t2 = f"{pref2} {base['t2']} ({ward_info['area']})"
        pairs.append({
            "pair_id": f"PAIR-{i + 1:04d}",
            "duplicate_group_id": group_id,
            "complaint_id_1": f"DUP-A-{i + 1:04d}",
            "text_1": t1,
            "complaint_id_2": f"DUP-B-{i + 1:04d}",
            "text_2": t2,
            "department": base["dept"],
            "urgency": base["urg"],
            "area": ward_info["area"],
            "ward": ward_info["ward"],
            "language": base["lang"],
            "is_duplicate": 1,
        })
    return pairs


def generate_budget_estimates() -> list[dict[str, Any]]:
    rows = []
    for dept, urg_map in SCENARIOS.items():
        for urg, items in urg_map.items():
            for idx, item in enumerate(items, start=1):
                rows.append({
                    "estimate_id": f"EST-{dept[:3].upper()}-{urg[:3].upper()}-{idx}",
                    "department": dept,
                    "urgency": urg,
                    "issue_archetype": item[0].replace("{street}", "Main Road").replace("{area}", "Ward"),
                    "secondary_department": item[2],
                    "min_cost_inr": item[5],
                    "max_cost_inr": item[6],
                    "avg_estimated_cost_inr": int((item[5] + item[6]) / 2),
                    "is_synthetic_estimate": True,
                })
    return rows


def generate_worker_activity() -> list[dict[str, Any]]:
    workers = [
        ("W-101", "Arun Kumar", "Water Supply", "Ward 1 - Adyar North"),
        ("W-102", "Priya Sundaram", "Roads and Infrastructure", "Ward 2 - Anna Nagar West"),
        ("W-103", "Karthik Raja", "Electricity", "Ward 3 - Mylapore East"),
        ("W-104", "Meena Devi", "Sanitation", "Ward 4 - Tambaram Central"),
        ("W-105", "Suresh Babu", "Public Health", "Ward 5 - Velachery South"),
        ("W-106", "Lakshmi Narayanan", "Police and Public Safety", "Ward 6 - T. Nagar Market"),
    ]
    rows = []
    for wid, name, dept, ward in workers:
        for day_offset in range(1, 8):
            # Inject an intentional bulk-closure review spike for W-104 on day 6
            closures = 26 if (wid == "W-104" and day_offset == 6) else RNG.randint(2, 6)
            avg_mins = 7 if (wid == "W-104" and day_offset == 6) else RNG.randint(45, 220)
            rows.append({
                "worker_id": wid,
                "worker_name": name,
                "department": dept,
                "ward": ward,
                "day_index": day_offset,
                "complaints_assigned": max(closures, RNG.randint(4, 8)),
                "complaints_closed": closures,
                "avg_closure_minutes": avg_mins,
                "photo_evidence_rate": round(0.18 if (wid == "W-104" and day_offset == 6) else RNG.uniform(0.75, 1.0), 2),
                "is_synthetic_demo": True,
            })
    return rows


def generate_ward_statistics() -> list[dict[str, Any]]:
    rows = []
    for idx, w in enumerate(WARDS):
        # Create intentional disparity on Ward 7 and Ward 11 for fairness audit demo
        if "Royapuram" in w["ward"] or "Ambattur" in w["ward"]:
            avg_hours = round(RNG.uniform(118.0, 152.0), 1)
            resolved_pct = round(RNG.uniform(44.0, 56.0), 1)
        else:
            avg_hours = round(RNG.uniform(24.0, 54.0), 1)
            resolved_pct = round(RNG.uniform(76.0, 92.0), 1)
        total = RNG.randint(40, 85)
        rows.append({
            "ward": w["ward"],
            "area": w["area"],
            "total_complaints": total,
            "resolved_complaints": int(total * (resolved_pct / 100.0)),
            "resolution_rate_pct": resolved_pct,
            "avg_resolution_hours": avg_hours,
            "latitude": w["lat"],
            "longitude": w["lng"],
            "is_synthetic_demo": True,
        })
    return rows


def write_csv(path: Path, rows: list[dict[str, Any]]) -> int:
    path.parent.mkdir(parents=True, exist_ok=True)
    if not rows:
        return 0
    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)
    return len(rows)


def main() -> None:
    SYNTH_DIR.mkdir(parents=True, exist_ok=True)
    complaints, urgency_rows, mixed_rows = generate_complaints_and_urgency()
    dup_pairs = generate_duplicate_pairs()
    budget_rows = generate_budget_estimates()
    worker_rows = generate_worker_activity()
    ward_rows = generate_ward_statistics()

    outputs = {
        "complaints.csv": write_csv(SYNTH_DIR / "complaints.csv", complaints),
        "mixed_language_complaints.csv": write_csv(SYNTH_DIR / "mixed_language_complaints.csv", mixed_rows),
        "mixed_language.csv": write_csv(SYNTH_DIR / "mixed_language.csv", mixed_rows),
        "duplicate_pairs.csv": write_csv(SYNTH_DIR / "duplicate_pairs.csv", dup_pairs),
        "urgency_dataset.csv": write_csv(SYNTH_DIR / "urgency_dataset.csv", urgency_rows),
        "budget_estimates.csv": write_csv(SYNTH_DIR / "budget_estimates.csv", budget_rows),
        "worker_activity.csv": write_csv(SYNTH_DIR / "worker_activity.csv", worker_rows),
        "ward_statistics.csv": write_csv(SYNTH_DIR / "ward_statistics.csv", ward_rows),
    }

    print("Generated synthetic datasets:")
    for fname, count in outputs.items():
        print(f"  - {fname}: {count} rows")


if __name__ == "__main__":
    main()
