#!/usr/bin/env python
# Copyright (C) 2002-2025 CERN for the benefit of the ATLAS collaboration

# This scripts selects the required set of modules from the geometry.json (contains all the modules from the Strip/Pixel Detectors) obtained using geometry_dat_to_json.py script.
# Each functions contains a small description of its purpose.

import json
import random
import os
import copy
from collections import defaultdict

def load_json(file_path = "Geometry.json"):

    '''
    Function to load properly module informations from an input json file.
    '''
    
    if file_path.endswith(".json"):
        try:
            with open(file_path, "r") as file:
                return json.load(file)
        except Exception as e:
            print(f"Can not read file at {file_path}: {e}.")
            return {}
    else:
        print("Unexpected input file or format.")
        return {}
    
def find(bec = None, layer_disk = None, phi = None, eta = None, side = None, asdec = False, input_data = "Geometry.json", output_file = "Geometry_find.json"):
    
    '''
    this can look for specific set of modules based on parameters: bec(barrel or end cap), layer_disk, phi, eta and side.
    '''

    data = load_json(input_data)
    IDs = []

    for ID, info in data.items():
        if bec is not None and int(info["BEC"]) != bec:
            continue

        if layer_disk is not None and int(info["LayerDisk"]) != layer_disk:
            continue

        if phi is not None and int(info["PhiModule"]) not in [i for i in phi]:
            continue
        
        if eta is not None and int(info["EtaModule"]) > eta:
            continue

        if side is not None and int(info["Side"]) != side:
            continue
        
        if asdec:
            info["Decimal_ID"] = str(int(ID, 16))

        IDs.append(ID)

    with open(output_file, "w") as f:
        selected_data = {ID: data[ID] for ID in IDs}
        json.dump(selected_data, f, indent=4)

    return IDs

def pick_one_random_module_per_stave_and_petal(n=2, infile = "StripGeometry.json", outfile = "two_random_modules_per_stave_and_petal.json"):

    data = load_json(infile)

    barrel_modules = defaultdict(list)
    endcap_modules = defaultdict(list)

    # ---- Group modules into barrel and endcaps ----
    for ID, info in data.items():

        info["Decimal_ID"] = str(int(ID, 16))

        # Barrel
        if int(info["BEC"]) == 0:
            barrel_modules[(int(info["LayerDisk"]), int(info["PhiModule"]))].append((ID, info))

        # Endcap
        if abs(int(info["BEC"])) == 2:
            endcap_modules[(int(info["BEC"]), int(info["LayerDisk"]), int(info["PhiModule"]))].append((ID, info))

    selected = {}

    # ---- Barrel selection ----
    for key, group in barrel_modules.items():
        # pick 1 random module
        ID1, info1 = random.choice(group)
        info1["Decimal_ID"] = str(int(ID1, 16))
        selected[ID1] = info1

        
        if n>1:
            ID2, info2 = random.choice(group)
            info2["Decimal_ID"] = str(int(ID2, 16))
            selected[ID2] = info2


        #side1 = int(info1["Side"])
        #opp_side = 1 - side1

        ## find matching module on opposite side
        #opp_candidates = [(ID, i) for ID,i in group if int(i["Side"]) == opp_side]

        #if opp_candidates:  # only if exists opposite side
        #    ID2, info2 = random.choice(opp_candidates)
        #    selected[ID1] = info1
        #    selected[ID2] = info2

    # ---- Endcap selection ----
    for key, group in endcap_modules.items():
        ID1, info1 = random.choice(group)
        info1["Decimal_ID"] = str(int(ID1, 16))
        selected[ID1] = info1

        if n>1:
            ID2, info2 = random.choice(group)
            info2["Decimal_ID"] = str(int(ID2, 16))
            selected[ID2] = info2


        #side1 = int(info1["Side"])
        #opp_side = 1 - side1

        #opp_candidates = [(ID, i) for ID,i in group if int(i["Side"]) == opp_side]

        #if opp_candidates:
        #    ID2, info2 = random.choice(opp_candidates)
        #    selected[ID1] = info1
        #    selected[ID2] = info2

    # ---- Write JSON ----
    with open(outfile, "w") as f:
        json.dump(selected, f, indent=4)

    return selected
    
def pick_one_per_stave_and_opposite_side(infile="StripGeometry.json", outfile="two_modules_opposite_sides.json"):
    
    # 1. Load Data
    with open(infile, 'r') as f:
        data = json.load(f)

    # 2. Group Data
    # Structure: groups[(BEC, Layer, Phi)][Eta] = { Side: (ID, Info) }
    groups = defaultdict(lambda: defaultdict(dict))

    for ID, info in data.items():
        info["Decimal_ID"] = str(int(ID, 16))

        bec = int(info["BEC"])
        # Filter for Barrel (0) and Endcaps (+-2)
        if bec == 0 or abs(bec) == 2:
            key = (bec, int(info["LayerDisk"]), int(info["PhiModule"]))
            eta = int(info["EtaModule"])
            side = int(info["Side"])
            groups[key][eta][side] = (ID, info)

    selected = {}

    # 3. Select Random Stereo Pair per Group
    for key, eta_map in groups.items():
        # Find Eta indices that have both Side 0 and Side 1
        valid_etas = [eta for eta, sides in eta_map.items() if 0 in sides and 1 in sides]
        
        if valid_etas:
            # Pick one random Eta location
            picked_eta = random.choice(valid_etas)
            
            # Add both sides to selection
            id_0, info_0 = eta_map[picked_eta][0]
            id_1, info_1 = eta_map[picked_eta][1]
            
            selected[id_0] = info_0
            selected[id_1] = info_1

    # 4. Write Output
    with open(outfile, "w") as f:
        json.dump(selected, f, indent=4)

    return selected
    

def merge(file_1 = "Geometry_1.json", file_2 = "Geometry_2.json", output_file = "Geometry_merge.json"):
    
    '''
    Function to merge any two json files produced with different configuration.
    '''
    
    data1 = load_json(file_1)
    data2 = load_json(file_2)
    IDs = []

    IDs.extend(data1.keys())
    IDs.extend(data2.keys())

    with open(output_file, "w") as f3:
        selected_data = {}
        for ID in IDs:
            if ID in data1:
                selected_data[ID] = data1[ID]
            elif ID in data2:
                selected_data[ID] = data2[ID]
        json.dump(selected_data, f3, indent=4)

    return IDs

def select_random(frac = 0, input_data = "Geometry.json", output_file = "Geometry_rand.json", seed = None):

    '''
    Function to select a given fraction of modules randomly from all the modules using Geometry.json as input. The seed can be change.
    '''
    
    data = load_json(input_data)
    IDs = []

    num = int(round(frac * len(data), 0))
    
    if seed:
        random.seed(seed)
    
    # Use of random.sample() instead of random.choice() to avoid selecting the same module multiple times.
    IDs = random.sample(list(data.keys()), k=num) 

    for ID, info in data.items():
        info["Decimal_ID"] = str(int(ID, 16))

    with open(output_file, "w") as f:
        # In a dictionary, keys must be unique. 
        # Therefore, if the same module is selected multiple times, 
        # the key will only appear once. 
        # As a result, the number of modules selected may not match the desired count.
        selected_data = {ID: data[ID] for ID in IDs}
        json.dump(selected_data, f, indent=4)

    return IDs      

def generate_uncorr(fractions = [], input_data = "Geometry.json", prefix = "Geometry_rand", output_dir = None, seed = None):
    
    '''
    Function to generate uncorrelated files. Each file contains randomly selected modules according to the values in fractions.

    Exemple : 
        Running : 
            generate_uncorr(fraction=[1,5], input_data = "PixelGeometry.json", prefix = "PixelGeometry" output_dir = "path/to/dir")
        will create 2 files:
            - PixelGeometry_1pct_corr.json : Contains 1% of modules from PixelGeometry.json file.
            - PixelGeometry_5pct_corr.json : Contains 5% of modules from PixelGeometry.json file (Some module can be in the first file but not the second one and vis versa.)
    '''
    
    if output_dir is None:
        raise ValueError(f"No output_dir was provided.")

    IDs = []
    for frac in sorted(fractions):
        output_file = f"{output_dir}/{prefix}_{int(frac*100)}pct_uncorr.json"
        data = select_random(frac, input_data, output_file, seed)
        
        IDs.append(data)

    return IDs

def generate_corr(fractions = [], input_data = "geometry.json", prefix = "Geometry_rand", output_dir = None, seed = None):

    '''
    Generate correlated files using a random selection for each fractions, but modules that have been selected are kept in the next files and removed from the input_data file.
    
    Exemple : 
        Running :
            generate_corr(fraction=[1,5], input_data = "PixelGeometry.json", prefix = "PixelGeometry" output_dir = "path/to/dir")
        will create 3 files : 
            - PixelGeometry_1pct_corr.json : Contains 1% of modules from PixelGeometry.json file
            - PixelGeometry_5pct_corr.json : Contains all selected modules in the 1% file + additional Pixel modules to get to a total of 5% module w.r.t to the input file, PixelGeometry.json
            - PixelGeometry_not_selected.json : Contains all modules that have not been randomly selected.

    '''
    
    if output_dir is None:
        raise ValueError(f"No output_dir was provided.")
    
    not_selected_yet_file=f"{output_dir}/{prefix}_not_selected.json"

    IDs = []
    output_files = []

    for i, frac in enumerate(sorted(fractions)):
        pct = int(frac*100)
        output_file = f"{output_dir}/{prefix}_{pct}pct_corr.json"
        output_file_temp = f"{output_dir}/{prefix}_{pct}pct_temp.json"
        
        if i == 0:
            data = select_random(frac, input_data, output_file, seed)
            data_not_masked = difference(input_data, output_file, not_selected_yet_file)
            output_files.append(output_file)

        else:
            new_frac = frac_convertor(frac, input_data, output_files[i-1], not_selected_yet_file)

            data_temp = select_random(new_frac, not_selected_yet_file, output_file_temp, seed)
            data_not_masked = difference(not_selected_yet_file, output_file_temp, not_selected_yet_file)

            data = merge(output_files[i-1], output_file_temp, output_file)
            output_files.append(output_file)

            os.remove(output_file_temp)
            del data_temp
            
        IDs.append(data)

        if i == len(fractions) - 1:
            IDs.append(data_not_masked)    

    return IDs

def difference(file_1 = "Geometry_1.json", file_2 = "Geometry_2.json", output_file = "Geometry_diff.json"):
    
    '''
    Function to perform the differnence between two json files produces with different configuration
    '''
    
    data1=load_json(file_1)
    data2=load_json(file_2)
    IDs = []

    IDs = [ID for ID in list(data1.keys()) if ID not in list(data2.keys())]

    with open(output_file, "w") as f:
        selected_data = {ID : data1[ID] for ID in IDs}
        json.dump(selected_data, f, indent=4)

    return IDs

def frac_convertor(frac = None, file_1 = "Geometry.json", file_2 = "Selected_geometry.json", file_3 = "Not_selected_yet.json"):
    
    '''
    Function used in the generate_corr() function to compute the new fraction of module to select.

    Since the input_data file in select_random() contains less and less modules as one selects them, the fraction of module to be selected has to be recompute to match the desired one.

    Exemple : 
        In file A, there are 100 modules. One wants to create two correlated files : 
            - file B : 10% of modules ( size = 10 modules )
            - file C : 50% of modules ( size = 50 modules = 10 modules from file A + 40 new modules )

            For file C, one can not use 0.5 as a fraction because it would select 45 modules and file C would contains 55 modules instead of 50, as desired:
            
                # of selected modules = len(file A - file B) * frac = (100 - 10) * 0.5 = 45
                So, 45 + 10 = 55 !

            The new fraction should be:

                new_frac = [ (number of wanted modules in final file) - (number of already selected modules) ] / (number of not yet selected modules) 
                         = [ (len(file A) * frac) - len(file B) ] / (len(file A - file B))
                         = [ 50 - 10 ] / 90
                         =  4/9 ~ 0.4445

            So the file C contains :

                # of selected modules = len(file A - file B) * new_frac = (100 - 10) * 4/9 = 40
                So, 40 + 10 = 50 !
    '''
 
    data1=load_json(file_1)
    data2=load_json(file_2)
    data3=load_json(file_3)

    nIDs1=len(data1)
    nIDs2=len(data2)
    nIDs3=len(data3)

    nIDs=int(frac*nIDs1) - nIDs2
    new_frac = nIDs / nIDs3 if nIDs3 > 0 else 1

    return new_frac







def select_random_staves_and_petals(input_data=None, output_file=None, asdec = None):
    data = {}

    with open(input_data) as f:
        if input_data.endswith(".json"):
            data = json.load(f)
        else:
            print("Unexpected input file or format.")
            return []

    IDs = []


    barrel_side_in_eta = -99
    barrel_side_in_eta = random.randint(0,1) 

    for i in range(4):
        barrel_layer = random.randint(0,3)
        barrel_phi = -99

        if(barrel_layer == 0):
                barrel_phi = random.randint(0, 27)   
        elif(barrel_layer == 1):
                barrel_phi = random.randint(0, 39)
        elif(barrel_layer == 2):
                barrel_phi = random.randint(0, 55)
        elif(barrel_layer == 3):
                barrel_phi = random.randint(0, 71)

        barrel_side = random.randint(0,1)

        for ID, info in data.items():
            #print(f"LayerDisk = {barrel_layer}, PhiModule = {barrel_phi}, and Side = {barrel_side}")
            correct_barrel_side_in_eta = False

            if barrel_side_in_eta == 0:
                correct_barrel_side_in_eta = int(info["EtaModule"]) < 0
            if barrel_side_in_eta == 1:
                correct_barrel_side_in_eta = int(info["EtaModule"]) > 0

            if info["BEC"] != str(0) or info["LayerDisk"] != str(barrel_layer) or info["PhiModule"] != str(barrel_phi) or info["Side"] != str(barrel_side) or (not correct_barrel_side_in_eta):
                continue

            if asdec:
                info["Decimal_ID"] = str(int(ID, 16))

            IDs.append(ID)


    for i in range(4):

        ec_layer = random.randint(0,5)
        ec_phi = random.randint(0, 63)
        ec_side = random.randint(0,1)

        pick_side = random.randint(0,1)
        if pick_side == 0:
            eta_side = -2
        else:
            eta_side = 2

        pick_petal = random.randint(0,31)

        #print(f"LayerDisk = {ec_layer}, PhiModule = {ec_phi}, and Side = {ec_side}")
        for ID, info in data.items():
            inner_petal_layer = False
            if((int(info["EtaModule"]) > 9)):
                inner_petal_layer = True
                #print(inner_petal_layer)

            outer_petal_layer = False
            if((int(info["EtaModule"]) < 10) and (int(info["EtaModule"]) > -1)):
                outer_petal_layer = True
                #print(int(info["EtaModule"]))
            
            #if info["BEC"] != str(eta_side) or info["LayerDisk"] != str(ec_layer) or info["PhiModule"] != str(pick_petal) or info["Side"] != str(ec_side):
            #    continue
            
            if info["BEC"] != str(eta_side) or info["LayerDisk"] != str(ec_layer) or ((inner_petal_layer and info["PhiModule"] not in [str(2 * pick_petal), str(2 * pick_petal + 1)]) or (outer_petal_layer and info["PhiModule"] != str(pick_petal))) or info["Side"] != str(ec_side):
                continue

            if asdec:
                info["Decimal_ID"] = str(int(ID, 16))

            IDs.append(ID)

    with open(output_file, "w") as f:
        selected_data = {ID: data[ID] for ID in IDs}
        json.dump(selected_data, f, indent=4)

    return IDs




def select_random_modules_from_each_staves_and_petals(
        input_data=None,
        mode="one",                # "one", "two", "back_to_back"
        output_file=None,
        asdec=None
    ):

    # "one" = one random module from each stave and each petal
    # "two" = two random modules from each stave and each petal
    # "back_to_back" = two random modules that are back to back i.e. stereo modules

    data = {}
    try:
        with open(input_data) as f:
            data = json.load(f)
    except Exception as e:
        print(f"Error loading file: {e}")
        return []

    IDs = []
    excluded_keys = {"Side", "Decimal_ID"}

    # BARREL SECTION
    phi_ranges = {0: 28, 1: 40, 2: 56, 3: 72}

    for barrel_layer, total_phis in phi_ranges.items():
        for barrel_phi in range(total_phis):
            for barrel_side_in_eta in range(2):
                stave_module_list = []
                barrel_side_filter = str(random.randint(0, 1))

                for ID, info in data.items():
                    info_bec = str(info.get("BEC", ""))
                    info_layer = str(info.get("LayerDisk", ""))
                    info_phi = str(info.get("PhiModule", ""))
                    info_side = str(info.get("Side", ""))
                    eta_mod = int(info.get("EtaModule", 0))

                    if info_bec != "0": continue
                    if info_layer != str(barrel_layer): continue
                    if info_phi != str(barrel_phi): continue

                    correct_eta_side = (eta_mod < 0) if barrel_side_in_eta == 0 else (eta_mod > 0)
                    if not correct_eta_side: continue

                    if mode == "one" and info_side != barrel_side_filter:
                        continue

                    if asdec:
                        info["Decimal_ID"] = str(int(ID, 16))

                    stave_module_list.append(ID)

                if not stave_module_list:
                    continue

                if mode == "one":
                    IDs.append(random.choice(stave_module_list))
                elif mode == "two":
                    IDs.append(random.choice(stave_module_list))
                    IDs.append(random.choice(stave_module_list))
                elif mode == "back_to_back":
                    back_to_back_map = {}
                    for mod_id in stave_module_list:
                        info = data[mod_id]
                        fingerprint = tuple(str(info[k]) for k in sorted(info.keys()) if k not in excluded_keys)
                        if fingerprint not in back_to_back_map:
                            back_to_back_map[fingerprint] = {"pos": None, "neg": None}
                        
                        s = str(info["Side"])
                        if s == "1": 
                            back_to_back_map[fingerprint]["pos"] = mod_id
                        elif s in ["0", "-1"]: 
                            back_to_back_map[fingerprint]["neg"] = mod_id

                    # Filter only complete pairs
                    valid_pairs = [p for p in back_to_back_map.values() if p["pos"] and p["neg"]]
                    if valid_pairs:
                        selected_pair = random.choice(valid_pairs)
                        IDs.append(selected_pair["pos"])
                        IDs.append(selected_pair["neg"])

    # ENDCAP SECTION
    for ec_layer in range(6):
        for pick_petal in range(32):
            for pick_side in range(2): 
                petal_module_list = []
                target_bec = "-2" if pick_side == 0 else "2"
                ec_side_filter = str(random.randint(0, 1))

                for ID, info in data.items():
                    info_bec = str(info.get("BEC", ""))
                    info_layer = str(info.get("LayerDisk", ""))
                    info_phi = str(info.get("PhiModule", ""))
                    info_side = str(info.get("Side", ""))
                    eta_mod = int(info.get("EtaModule", 0))

                    if info_bec != target_bec or info_layer != str(ec_layer):
                        continue

                    inner_petal = eta_mod > 9
                    outer_petal = 0 <= eta_mod <= 9

                    if inner_petal and info_phi not in [str(2*pick_petal), str(2*pick_petal + 1)]:
                        continue
                    if outer_petal and info_phi != str(pick_petal):
                        continue

                    if mode == "one" and info_side != ec_side_filter:
                        continue
                    
                    if asdec:
                        info["Decimal_ID"] = str(int(ID, 16))

                    petal_module_list.append(ID)

                if not petal_module_list: 
                    continue

                if mode == "one":
                    IDs.append(random.choice(petal_module_list))
                elif mode == "two":
                    IDs.append(random.choice(petal_module_list))
                    IDs.append(random.choice(petal_module_list))
                elif mode == "back_to_back":
                    back_to_back_map = {}
                    for mod_id in petal_module_list:
                        info = data[mod_id]
                        fingerprint = tuple(str(info[k]) for k in sorted(info.keys()) if k not in excluded_keys)
                        if fingerprint not in back_to_back_map:
                            back_to_back_map[fingerprint] = {"pos": None, "neg": None}
                        
                        s = str(info["Side"])
                        if s == "1":
                            back_to_back_map[fingerprint]["pos"] = mod_id
                        elif s in ["0", "-1"]:
                            back_to_back_map[fingerprint]["neg"] = mod_id
                    
                    valid_pairs = [p for p in back_to_back_map.values() if p["pos"] and p["neg"]]
                    if valid_pairs:
                        selected_pair = random.choice(valid_pairs)
                        IDs.append(selected_pair["pos"])
                        IDs.append(selected_pair["neg"])

    # OUTPUT
    if output_file and IDs:
        with open(output_file, "w") as f:
            json.dump({mid: data[mid] for mid in IDs}, f, indent=4)
        print(f"Success: Selected {len(IDs)} modules in mode '{mode}'. Saved to {output_file}")

    return IDs


if __name__ == "__main__": 

    current_dir = os.path.dirname(os.path.abspath(__file__)) # For the examples to work.

    '''
    Generate 1 file with pixel modules from the layer 0 in the barrel (i.e the InnerMostLayer).
    '''

    #data = find(bec = 0, layer_disk = 0, phi = None, eta = None, side = None, asdec = False, input_data = "StripGeometry.json", output_file = "IBL_modules.json")
    #pick_one_random_module_per_stave_and_petal(infile = "StripGeometry.json")
    #pick_one_per_stave_and_opposite_side(infile="StripGeometry.json")

    select_random_modules_from_each_staves_and_petals(
        input_data= "StripGeometry.json",
        mode = "back_to_back",                # "one", "two", "back_to_back" 
        output_file="updated_two_modules_opposite_sides.json",
        asdec = True)


    '''
    Generate 1 file with 5% of strip modules.
    '''

    # data = select_random(frac = 0.5, input_data = "StripGeometry.json", output_file= "StripGeometry_rand_5pct.json", seed = 1234)


    '''
    Generate 4 uncorrelated files with randomly selected modules according to 1, 5, 10 and 15% of the pixel modules in the input_data file (e.g PixelGeometry.json). 
    '''

    # data = generate_uncorr(fractions = [0.01, 0.05, 0.1, 0.15], input_data = "PixelGeometry.json", prefix = "PixelGeometry", output_dir = current_dir, seed = 1234)


    '''
    Generate 4 correlated files with randomly selected modules according to 1, 5, 10 and 15% of the input_data file size (e.g PixelGeometry.json). 
    Each file contains modules that have been masked in the previous configuration.
    '''

    # data = generate_corr(fractions = [0.01, 0.05, 0.1, 0.15], input_data = "PixelGeometry.json", prefix = "PixelGeometry", output_dir = current_dir, seed = 1234)

