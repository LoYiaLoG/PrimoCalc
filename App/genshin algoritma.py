import random
from collections import Counter

def run_ultimate_genshin_sim():
    print("=== GACHA HACKER PRO V5.0 (CHRONOLOGICAL EDITION) ===")
    print("Enter values, or leave blank and press ENTER to use the default values in brackets.\n")
    
    def ask_int(prompt, default, min_val, max_val=None):
        while True:
            raw = input(prompt).strip()
            if raw == "":
                return default
            try:
                val = int(raw)
                if val < min_val or (max_val is not None and val > max_val):
                    if max_val is not None:
                        print(f"Invalid range! Please enter a number between {min_val} and {max_val}.")
                    else:
                        print(f"Invalid range! Please enter a number >= {min_val}.")
                    continue
                return val
            except ValueError:
                print("Invalid input! Please enter a valid integer.")

    def ask_yn(prompt):
        while True:
            val = input(prompt).strip().upper() or 'N'
            if val in ('Y', 'N'):
                return val == 'Y'
            print("Invalid input! Please enter only 'Y' or 'N'.")

    trials = ask_int("Number of trials (1 - 1,000,000, Default: 100,000): ", 100000, 1, 1000000)

    start_pity_5 = ask_int("Current 5-Star Pity (0-89) [Default: 0]: ", 0, 0, 89)
    start_guar_5 = ask_yn("Do you have a 5-Star Guarantee? [Y/N] (N): ")
    
    start_cr_counter = ask_int("Capturing Radiance Counter (0-3) [Default: 0]: ", 0, 0, 3)
    
    start_pity_4 = ask_int("\nCurrent 4-Star Pity (0-9) [Default: 0]: ", 0, 0, 9)
    start_guar_4 = ask_yn("Do you have a 4-Star Guarantee? [Y/N] (N): ")
    
    init_c5 = ask_int("\nTarget 5-Star Starting Cons (-1 to 6) [Default: 0]: ", 0, -1, 6)
    init_c4_target = ask_int("Target 4-Star Starting Cons (-1 to 6) [Default: 0]: ", 0, -1, 6)
    init_c4_std1 = ask_int("Rate-Up 4-Star 1 Starting Cons (-1 to 6) [Default: 0]: ", 0, -1, 6)
    init_c4_std2 = ask_int("Rate-Up 4-Star 2 Starting Cons (-1 to 6) [Default: 0]: ", 0, -1, 6)
    
    initial_wishes = ask_int("\nTotal Wish Budget [Default: 0]: ", 0, 0)
    start_starglitter = ask_int("Current Starglitter [Default: 0]: ", 0, 0)
    
    print(f"\n[*] Simulating {trials} parallel universes... Please wait.\n")

    results_5_star = []
    results_4_target = []
    results_4_std1 = []
    results_4_std2 = []
    
    # KOPYA SAYILARI (Cons Sınırı Olmadan)
    raw_copies_target = []
    raw_copies_std1 = []
    raw_copies_std2 = []
    
    eff_wishes_results = []
    stardust_results = []
    radiance_triggers_list = []
    
    scenario_tracker = Counter()

    for _ in range(trials):
        wishes = initial_wishes
        starglitter = start_starglitter
        stardust = 0
        total_pulls = 0
        radiance_count = 0
        
        pity_5 = start_pity_5
        guar_5 = start_guar_5
        cr_counter = start_cr_counter
        
        pity_4 = start_pity_4
        guar_4 = start_guar_4
        
        c5_count = init_c5
        c4_target = init_c4_target
        c4_std1 = init_c4_std1
        c4_std2 = init_c4_std2
        
        copies_target = 0
        copies_std1 = 0
        copies_std2 = 0
        
        lost_5050_count = 0
        standard_4star_count = 0
        
        # Kronolojik Sıralama Deposu
        five_star_sequence = []
        
        while wishes > 0 or starglitter >= 5:
            if starglitter >= 5:
                added = starglitter // 5
                wishes += added
                starglitter = starglitter % 5
                
            if wishes <= 0: break
                
            wishes -= 1
            total_pulls += 1
            pity_5 += 1
            pity_4 += 1
            
            prob_5 = 0.006 + (0.06 * (pity_5 - 73)) if pity_5 >= 74 else 0.006
            if pity_5 >= 90: prob_5 = 1.0
                
            prob_4 = 0.051 + 0.51 if pity_4 >= 9 else 0.051
            if pity_4 >= 10: prob_4 = 1.0
                
            roll = random.random()
            
            # --- 5 YILDIZ ---
            if roll < prob_5:
                pity_5 = 0
                if guar_5:
                    # Guaranteed featured 5-star: does not alter Capturing Radiance counter
                    c5_count += 1
                    guar_5 = False
                    starglitter += 25 if c5_count > 6 else 10
                    five_star_sequence.append(f"C{c5_count}")
                else:
                    # Capturing Radiance Counter (0-3) model (55.00% consolidated 50/50 win rate)
                    if cr_counter >= 3:
                        c5_count += 1
                        cr_counter = 1
                        radiance_count += 1
                        starglitter += 25 if c5_count > 6 else 10
                        five_star_sequence.append(f"C{c5_count}(✨Radiance)")
                    elif random.random() < 0.5:
                        c5_count += 1
                        cr_counter = max(0, cr_counter - 1)
                        starglitter += 25 if c5_count > 6 else 10
                        five_star_sequence.append(f"C{c5_count}")
                    else:
                        if cr_counter == 2 and random.random() < (1 / 11):
                            c5_count += 1
                            cr_counter = 1
                            radiance_count += 1
                            starglitter += 25 if c5_count > 6 else 10
                            five_star_sequence.append(f"C{c5_count}(✨Radiance)")
                        else:
                            guar_5 = True
                            cr_counter = min(3, cr_counter + 1)
                            lost_5050_count += 1
                            starglitter += 10
                            five_star_sequence.append("Standard")
                            
            # --- 4 YILDIZ ---
            elif roll < prob_5 + prob_4:
                pity_4 = 0
                if guar_4 or random.random() < 0.5:
                    guar_4 = False
                    char_roll = random.random()
                    if char_roll < 1/3:
                        c4_target += 1
                        copies_target += 1
                        starglitter += 5 if c4_target > 6 else 2
                    elif char_roll < 2/3:
                        c4_std1 += 1
                        copies_std1 += 1
                        starglitter += 5 if c4_std1 > 6 else 2
                    else:
                        c4_std2 += 1
                        copies_std2 += 1
                        starglitter += 5 if c4_std2 > 6 else 2
                else:
                    guar_4 = True
                    standard_4star_count += 1
                    starglitter += 2 
            else:
                stardust += 15

        # Evren Bitti - Kaydet
        results_5_star.append(c5_count)
        results_4_target.append(c4_target)
        results_4_std1.append(c4_std1)
        results_4_std2.append(c4_std2)
        
        raw_copies_target.append(copies_target)
        raw_copies_std1.append(copies_std1)
        raw_copies_std2.append(copies_std2)
        
        eff_wishes_results.append(total_pulls)
        stardust_results.append(stardust)
        radiance_triggers_list.append(radiance_count)
        
        # Olası Senaryo için Sequence'i Tuple yapıp kaydet
        seq_tuple = tuple(five_star_sequence)
        scenario_tracker[(c5_count, c4_target, lost_5050_count, radiance_count, seq_tuple)] += 1

    # --- PRINT FUNCTION ---
    def print_char_stats(name, result_list, raw_list=None):
        print(f"\n🌟 {name.upper()} PROBABILITIES:")
        max_c = max(result_list)
        
        if raw_list:
            avg_copies = sum(raw_list) / trials
            print(f"   [!] Average Raw Copies Obtained: {avg_copies:.2f} (ignoring constellation cap)")
        
        print("  [STAY AT EXACT CONSTELLATION]")
        for target_c in range(0, min(7, max_c + 1)):
            exact_prob = sum(1 for c in result_list if c == target_c) / trials * 100
            if exact_prob > 0.01: print(f"   - Exactly C{target_c}: {exact_prob:.2f}%")
                
        print("  [REACH AT LEAST THIS CONSTELLATION]")
        for target_c in range(0, min(7, max_c + 1)):
            cum_prob = sum(1 for c in result_list if c >= target_c) / trials * 100
            if cum_prob > 0.01: print(f"   - At Least C{target_c}: {cum_prob:.2f}%")

    # --- OUTPUTS ---
    print("\n" + "="*60)
    print("💎 ULTIMATE GACHA REPORT 💎")
    print("="*60)
    
    avg_eff_wishes = sum(eff_wishes_results) / trials
    avg_stardust = sum(stardust_results) / trials
    total_cr_triggers = sum(radiance_triggers_list)
    cr_prob = sum(1 for r in radiance_triggers_list if r > 0) / trials * 100
    
    print(f"💸 Effective budget with Starglitter refunds: {avg_eff_wishes:.1f} Wishes on average!")
    print(f"✨ Accumulated Stardust: {avg_stardust:.0f} on average.")
    print(f"🔥 Capturing Radiance triggered {total_cr_triggers} times across all trials!")
    print(f"🔥 Chance to trigger Capturing Radiance AT LEAST ONCE with this budget & counter: {cr_prob:.2f}%\n")

    print_char_stats("Target 5-Star", results_5_star)
    print_char_stats("Target 4-Star", results_4_target, raw_copies_target)
    print_char_stats("Rate-Up 4-Star 1", results_4_std1, raw_copies_std1)
    print_char_stats("Rate-Up 4-Star 2", results_4_std2, raw_copies_std2)

    print("\n" + "="*60)
    print("🔮 MOST LIKELY CHRONOLOGICAL SCENARIO (THE MOST LIKELY OUTCOME)")
    print("="*60)
    
    most_likely_scenario, frequency = scenario_tracker.most_common(1)[0]
    ml_c5, ml_c4, ml_lost, ml_rad, ml_seq = most_likely_scenario
    ml_percentage = (frequency / trials) * 100
    
    seq_str = " ➔ ".join(ml_seq) if ml_seq else "No 5-Star obtained"
    
    print(f"In {frequency} out of {trials} trials ({ml_percentage:.2f}%), the most likely outcome is:")
    print(f" ➣ CHRONOLOGICAL 5-STAR ORDER: [ {seq_str} ]")
    print(f" ➣ Target 5-Star: {'C' + str(ml_c5) if ml_c5 >= 0 else 'None'}, Target 4-Star: {'C' + str(ml_c4) if ml_c4 >= 0 else 'None'}.")
    print(f" ➣ 50/50 Losses: {ml_lost} times.")
    print(f" ➣ Capturing Radiance Triggers: {ml_rad} times.")
    print("="*60)

if __name__ == "__main__":
    run_ultimate_genshin_sim()