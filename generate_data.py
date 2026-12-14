import pandas as pd
import numpy as np
from datetime import datetime, timedelta
np.random.seed(42)

# 1. asset_master.csv
assets = [
 ["M001","CNC Milling Machine","Line 1","A",2019,7],
 ["M002","CNC Lathe","Line 1","A",2020,6],
 ["M003","Injection Moulding","Line 2","A",2018,8],
 ["M004","Air Compressor","Utility","A",2017,9],
 ["M005","Hydraulic Press","Line 2","B",2021,5],
 ["M006","Conveyor Belt System","Line 1","B",2020,6],
 ["M007","Cooling Pump","Utility","B",2022,4],
 ["M008","Packaging Machine","Line 3","B",2019,7],
 ["M009","Welding Robot","Line 3","C",2021,5],
 ["M010","Drilling Machine","Line 2","C",2020,6],
 ["M011","Generator 250kVA","Utility","A",2018,8],
 ["M012","Furnace","Line 2","A",2017,9],
 ["M013","Forklift","Logistics","C",2022,4],
 ["M014","Grinding Machine","Line 1","B",2019,7],
 ["M015","Boiler","Utility","A",2016,10],
]
pd.DataFrame(assets, columns=["Asset_ID","Machine_Name","Line","Criticality","Install_Year","Age_Years"]).to_csv("asset_master.csv", index=False)

# 2. spare_inventory.csv
parts = [
 ["P001","Bearing 6205","M001,M002,M014",4,10,1250,"Bearing Suppliers Ltd",7],
 ["P002","V-Belt A-48","M006,M008",2,6,450,"BeltCo India",5],
 ["P003","Hydraulic Filter","M005,M012",6,8,980,"FilterTech",10],
 ["P004","Proximity Sensor","M009,M002",8,5,1850,"SensorWorld",12],
 ["P005","Air Filter","M004,M011",3,5,720,"FilterTech",4],
 ["P006","Motor Brush Set","M001,M003",0,4,650,"ElectroParts",9],
 ["P007","Coolant Pump Seal","M007,M001",5,6,1100,"SealPro",8],
 ["P008","PLC Relay","M003,M008",12,6,2400,"ElectroParts",14],
 ["P009","Gear Oil 20L","M002,M006,M014",9,10,3200,"LubeIndia",3],
 ["P010","Heater Coil","M012,M003",1,3,5400,"HeatEquip",15],
 ["P011","Conveyor Roller","M006",7,8,2100,"BeltCo India",6],
 ["P012","Solenoid Valve","M005,M008",4,5,1650,"ValveCorp",11],
 ["P013","Thermocouple","M012",2,4,950,"HeatEquip",7],
 ["P014","Chain Link Set","M006,M008",10,6,1350,"BeltCo India",5],
 ["P015","Control Panel Fuse","M001,M003,M009",15,10,180,"ElectroParts",2],
 ["P016","Pneumatic Cylinder","M005",1,3,4800,"ValveCorp",13],
 ["P017","Cutting Tool Insert","M001,M002",20,25,850,"ToolMaster",4],
 ["P018","Compressor Oil Filter","M004",2,5,1150,"FilterTech",6],
 ["P019","Servo Motor Cable","M009",1,2,6800,"ElectroParts",18],
 ["P020","Safety Door Switch","M003,M009",6,4,1250,"SensorWorld",9],
 ["P021","Water Pump Impeller","M007",3,4,2900,"SealPro",10],
 ["P022","Pressure Gauge","M004,M012",8,5,780,"ValveCorp",5],
 ["P023","Lubrication Nozzle","M014,M002",11,8,320,"LubeIndia",4],
 ["P024","Servo Drive Belt","M009",0,3,2250,"BeltCo India",16],
 ["P025","Boiler Safety Valve","M015",1,2,8900,"ValveCorp",20],
]
pd.DataFrame(parts, columns=["Part_ID","Part_Name","Mapped_Assets","Current_Stock","Min_Stock","Unit_Cost","Vendor","Lead_Time_Days"]).to_csv("spare_inventory.csv", index=False)

# 3. demand_history.csv
rows=[]
for pid in [f"P{str(i).zfill(3)}" for i in range(1,26)]:
    for m in ["2026-07","2026-08","2026-09","2026-10","2026-11","2026-12"]:
        v = int(np.random.normal(6,2.5))
        if v < 1: v = 1
        rows.append([m,pid,v])
pd.DataFrame(rows, columns=["Month","Part_ID","Usage_Qty"]).to_csv("demand_history.csv", index=False)

# 4. work_orders.csv
rows=[]
for i in range(120):
    d = datetime(2026,6,1)+timedelta(days=int(np.random.randint(0,180)))
    rows.append([f"WO-{1000+i}", f"M{str(int(np.random.randint(1,16))).zfill(3)}", d.strftime("%Y-%m-%d"), str(np.random.choice(["Daily Check","Weekly Greasing","Monthly Overhaul","Breakdown Repair","Preventive Replacement"])), str(np.random.choice(["Completed","Completed","Pending"])), int(np.random.randint(1,24)), str(np.random.choice(["Bearing sound vastondhi","Vibration high","Oil leak","Normal","Temperature high","Belt loose"]))])
pd.DataFrame(rows, columns=["WO_ID","Asset_ID","Date","Activity_Group","Status","Downtime_Hours","Maintenance_Notes"]).to_csv("work_orders.csv", index=False)

# 5. sensor_readings.csv
rows=[]
for mid in [f"M{str(i).zfill(3)}" for i in range(1,16)]:
    for day in range(30):
        d = datetime(2026,11,1)+timedelta(days=day)
        rows.append([d.strftime("%Y-%m-%d"), mid, round(float(np.random.uniform(50,85)),1), round(float(np.random.uniform(1.2,5.2)),2), int(np.random.randint(18,24))])
pd.DataFrame(rows, columns=["Date","Asset_ID","Temperature_C","Vibration_mm_s","Running_Hours_Day"]).to_csv("sensor_readings.csv", index=False)

# 6. production_schedule.csv
prod=[]
for i in range(14):
    d = datetime(2026,12,15)+timedelta(days=i)
    prod.append([d.strftime("%Y-%m-%d"), str(np.random.choice(["Line 1","Line 2","Line 3"])), str(np.random.choice(["High","Medium","High","Low"])), int(np.random.randint(80,100))])
pd.DataFrame(prod, columns=["Date","Line","Production_Load","Target_Percent"]).to_csv("production_schedule.csv", index=False)
print("All 6 CSVs Created!")