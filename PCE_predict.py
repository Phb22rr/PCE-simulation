import numpy as np
import matplotlib.pyplot as plt
from scipy.interpolate import interp1d
import re
from pathlib import Path
import pandas as pd
import argparse
import csv

h = 6.62606957 * 10 ** -34 #kg m**2 / s == J s
c0 = 299792458 # m/s
e = 1.602176565 * 10 **-19
kb = 1.3806488*10**-23

#load terms from the terminal
parser = argparse.ArgumentParser(description="Input initial parameters for fit.")
parser.add_argument("--DirectorySimulation", type=str, default=None, help="Directory to the simulation of interest.")
parser.add_argument("--Max_J0rad_value", type=float, default=5, help="Value for the maximum value you want to screen the black body flux and EQE at low energy (eV scale). This is set to 5eV by default.")
parser.add_argument("--DirectoryUV_Vis", type=str, default=None, help="Maybe temporary abosrbance file to find the EQE of the material. Required file, default is zero.")
parser.add_argument("--radiation", type=str, default=None, help="Part of dictionary filter. default is none")
parser.add_argument("--radEnergy", type=str, default=None, help="Part of dictionary filter. Default is none. Units keV")
parser.add_argument("--material", type=str, default=None, help="Part of dicitonary filter. Default is none. No subscripts etc. just FAPbI3 or whatnot")
parser.add_argument("--thickness", type=str, default=None, help="Part of dictionary filter. Default is none. Units are mm")
parser.add_argument("--noParticles", type=str, default=None, help="Part of dictionary filter. Default is none.")
parser.add_argument("--Physics_list", type=str, default="QGSP_BIC_HP_WVI", help="Part of dictionary filter. Default is QGSP_BIC_HP_WVI.")
parser.add_argument("--SourceDistance", type=str, default="1", help="Part of dictionary filter. Default is 1. Units are mm")
#Electron50.0keV_FAPbBr3_0.0001mm_1000particles_QGSP_BIC_HP_WVI_SourceDist1mm_df

#make the loaded terms into working parameters
directory_to_simulation = parser.parse_args().DirectorySimulation
max_j0rad_eV_term_i_dont_know = parser.parse_args().Max_J0rad_value
absorbance_directory = parser.parse_args().DirectoryUV_Vis
radiation = parser.parse_args().radiation
radEnergy = parser.parse_args().radEnergy
material = parser.parse_args().material
thickness = parser.parse_args().thickness
noParticles = parser.parse_args().noParticles
Physics = parser.parse_args().Physics_list
sourceDist = parser.parse_args().SourceDistance

#filtered key
filtered_key = f"{radiation}{radEnergy}keV_{material}_{thickness}mm_{noParticles}particles_{Physics}_SourceDist{sourceDist}mm_df"
print(filtered_key)
#dictionary and directory from simulation stuffs. 
def load_data_files(directory, 
                    material=["MAPbI3", "MAPbBr3", "MAPbBr3", "FAPbBr3", "CsPbBr3"], 
                    radiation=["Electron", "Gamma", "Alpha", "Neutron", "Proton", "Am-241", "Sr-90", "Fe-55"]):
    directory = Path(directory)
    dictionary1 = {}

    for i in radiation:
        for m in material:
            #print(f"Radiation: {i}, Material: {m}")
            energy_list = []
            no_particles_list =[]
            #directory = Path(f"D:\\University\\code\\Data --- simulations\\IEL deposition\\{m}\\{i}\\150MeV_Upper_limits")

            if i in ("Am-241", "Sr-90", "Fe-55"):
                naming_system = re.compile(fr"{m}_{i}_PerovThick(\d+)\.(\d+)mm_SourceDist(.+)mm_(\d+)particles_(.+)_Compact_experimentalSetup.csv")
                something = fr"{m}_{i}_PerovThick*.*mm_SourceDist*mm_*particles_*_Compact_experimentalSetup.csv"
            elif i in ("Electron", "Gamma", "Alpha", "Neutron", "Proton"):
                naming_system = re.compile(fr"{m}_{i}_PerovThick(\d+)\.(\d+)mm_([^_]+)keV_SourceDist(.+)mm_(\d+)particles_(.+)_Compact_experimentalSetup.csv")
                something = fr"{m}_{i}_PerovThick*.*mm_*keV_SourceDist*mm_*particles_*_Compact_experimentalSetup.csv"
            else:
                print("Error matching the naming system.")
            #print(naming_system)
            #print(something)

            for file in directory.glob(something):
                match = naming_system.match(file.name)
                #print(match)
                if match:
                    if i in ("Am-241", "Sr-90"):
                        pre_dot_thickness = match.group(1)
                        thickness_load = match.group(2)
                        source_distance = match.group(3)
                        no_particles = match.group(4)
                        physics = match.group(5)
                    elif i in ("Electron", "Gamma", "Alpha", "Neutron", "Proton"):
                        pre_dot_thickness = match.group(1)
                        thickness_load = match.group(2)
                        source_distance = match.group(4)
                        incident_rad_keV = match.group(3)
                        no_particles = match.group(5)
                        physics = match.group(6)
                    else:
                        print("Error matching the groups.")

                    if physics in ["G4EmStandardPhysicsSS",
                                    "G4EmStandardPhysics",
                                    "QGSP_BERT",
                                    "QGSP_BERT_HP",#]:#,
                                    
                                    "FTFP_BIC_HP_EMZ",
                                    "QGSP_BERT_EMZ",
                                    "QGSP_BIC_EMZ"]:#,
                    #                #"QGSP_BIC_HP_WVI"]:
                        continue
                    #elif f"{pre_dot_thickness}.{thickness_load}" in ["1.0", "0.1", "0.0009", 
                    #                                                 "0.01", 
                    #                                                 "0.001", 
                    #                                                 "0.002", "0.003", 
                    #                                                 "0.004", 
                    #                                                 "0.005", "0.006", "0.007", "0.008", "0.009"]:#"1.0"
                        #continue
                    #globals()[f"Electron{energy}keV_df"] = pd.read_csv(file)
                    #print(f"{i}_{energy}keV_0.{thickness_load}mm_df")
                    #print(i)
                    if i in ("Am-241", "Sr-90"):
                        dictionary1[f"{i}_{m}_{pre_dot_thickness}.{thickness_load}mm_{no_particles}particles_{physics}_SourceDist{source_distance}mm_df"] = pd.read_csv(file) 
                    elif i in ("Electron", "Gamma", "Alpha", "Neutron", "Proton"):
                        dictionary1[f"{i}{incident_rad_keV}keV_{m}_{pre_dot_thickness}.{thickness_load}mm_{no_particles}particles_{physics}_SourceDist{source_distance}mm_df"] = pd.read_csv(file)
    #print(dictionary1.keys())
    return dictionary1
def dict_param_extract(dictionary_key):    
    #print(key)
    key_naming_system = re.compile(fr"([^_]+)_([^_]+)_(\d+)\.(\d+)mm_(\d+)particles_(.+)_SourceDist(.+)mm_df")
    match = key_naming_system.match(dictionary_key)
    if match:
        radiation = match.group(1)
        material = match.group(2)
        thickness = match.group(3) + "." + match.group(4)
        no_particles = match.group(5)
        physics = match.group(6)
        source_distance = match.group(7)
    return radiation, material, thickness, no_particles, physics, source_distance

#lists of sources and whatnot
def activity_list(source_name):
    if source_name == "Am-241":
        activity_bq = 71 * (10 **(3))
    elif source_name == "Sr-90":
        activity_bq = 200 * (10 **3)
    elif source_name == "Fe-55":
        activity_bq = 2.7 * (10 ** 6)

    elif source_name.startswith("Alpha"):
        activity_bq = 1 * 10 ** 3
        #print("Arbituary activity selected as activity is not applicable to the source.")
    elif source_name.startswith("Electron"):
        activity_bq = 1 * 10 ** 3
        #print("Arbituary activity selected as activity is not applicable to the source.")
    elif source_name.startswith("Gamma"):
        activity_bq = 1 * 10 ** 3
        #print("Arbituary activity selected as activity is not applicable to the source.")
    elif source_name.startswith("Neutron"):
        activity_bq = 1 * 10 ** 3
        #print("Arbituary activity selected as activity is not applicable to the source.")
    elif source_name.startswith("Proton"):
        activity_bq = 1 * 10 ** 3
        #print("Arbituary activity selected as activity is not applicable to the source.")
    else:
        print("Error: Radiation not found")
    return activity_bq
def bandgap_list(material_name):
    if material_name == "MAPbI3":
        E_g = 1.6
    elif material_name == "MAPbBr3":
        E_g = 2.25
    elif material_name == "FAPbBr3":
        E_g = 2.2
    elif material_name == "CsPbBr3":
        E_g = 2.3
    else:
        print("Material not in the material list, please add it")
    return E_g

#getting the values for the J0rad term
#prepare the arbituary np.linspace.
#0eV illogical therefore start one iterationhigher
points_per_eV = 10000/4
end_point = max_j0rad_eV_term_i_dont_know
number_points = points_per_eV * end_point
start = end_point/(number_points - 1)
energy_eV = np.linspace(start, end_point, int(number_points-1))
#functions
def blackbody_flux(energy_eV, #give it a random list in energy units (based on other data of course).
                   T): #temp in kelvin
    h = 6.62606957 * 10 ** -34 #kg m**2 / s == J s
    c0 = 299792458 # m/s
    kbt = 1.3806488*10**-23 * T # J == kg m**2 / s**2
    q = 1.602176565 * 10 **-19
    wavelength = h*c0/(energy_eV * q)

    for index, val in enumerate(wavelength):
        if val == np.inf:
            print(f"Energy(eV) {energy_eV[index]} => wavelength = np.inf. Don't include 0eV in energy_eV.")
            break
    
    #print(np.max(wavelength))

    numerator = 2*np.pi*h*(c0**2)/(wavelength**5) # (J=kg m^2 s^-2) s * m**2 s**-2 * m**-5 = J s^-1 m^-3 https://phys.libretexts.org/Bookshelves/University_Physics/University_Physics_(OpenStax)/University_Physics_III_-_Optics_and_Modern_Physics_(OpenStax)/06%3A_Photons_and_Matter_Waves/6.02%3A_Blackbody_Radiation?googsrc=ai-uk
    #print(numerator)

    denominator = np.expm1(h*c0/(wavelength*kbt)) #https://phys.libretexts.org/Bookshelves/University_Physics/University_Physics_(OpenStax)/University_Physics_III_-_Optics_and_Modern_Physics_(OpenStax)/06%3A_Photons_and_Matter_Waves/6.02%3A_Blackbody_Radiation?googsrc=ai-uk
    
    #print(denominator)
    Spectral_intensity = numerator / denominator # J s^-1 m^-3
    Conversion = wavelength / (h*c0/(q*wavelength)) #m / eV
    #print(f"m-->eV conversion: {Conversion}")
    Spectral_intensity_per_eV = Spectral_intensity * Conversion #J s**-1 m**-2 eV**-1
    conversion2 = 1/(energy_eV*q) #counts per J
    flux_eV = Spectral_intensity_per_eV * conversion2 #photon counts per s per m**2
    #Power_intensity = Spectral_intensity
    #J_per_count = energy_eV * q# J count**-1
    #flux = Power_intensity / J_per_count #counts m^-2 s^-1
    #function_per_joule = function_per_wavelength * (wavelength**2 /(h*c0)) # counts s**-1 m**-2 J**-1
    #function_per_eV = function_per_joule * q # counts s**-1 m**-2 eV **-1) == Flux per eV
    #flux = function_per_eV * energy_eV # counts s**-1 m**-2 == flux
    #wavelength_nm = wavelength * 10 ** 9

    #plotting
    #plt.plot(energy_eV, flux, label="old")
    #plt.plot(energy_eV, flux_eV, label="new")
    #plt.scatter(energy_eV, function_per_eV, label="flux per eV")
    #plt.xlabel(r"Energy $(eV)$")
    #plt.ylabel(r"Flux $(Counts$ $s^{-1} m^{-2} eV^{-1})$")
    #plt.legend()
    #plt.xscale("log")
    #plt.yscale("log")
    #plt.ylim(1, 0.4 * 10**18)
    return flux_eV
def photon_EQE(energy_eV, absorbance, #needs to be a [[energy(ev)], [absorbance]]
               E_g): #eV 
    EQE_list = np.zeros_like(energy_eV)
    for index, val in enumerate(energy_eV): #please update!!!
        if val < E_g:
            EQE_list[index] = 0
        elif val == E_g:
            EQE_list[index] = 1
        elif val > E_g:
            EQE_list[index] = 1

    sorted_indicies = np.argsort(absorbance[0])
    absorbance_energy = absorbance[0][sorted_indicies]
    absorbance_OD = absorbance[1][sorted_indicies]

    #plt.plot(absorbance_energy, absorbance_OD, label="absorbance")
    absorbance_func_OD = np.interp(energy_eV, absorbance_energy, absorbance_OD)
    fraction_absorbed = 1 - 10 ** -absorbance_func_OD #from O.D. = -log10(I0/I(eV) = AbsbTnc)
    #plt.plot(energy_eV, fraction_absorbed, label="absorpTance")
    #plt.legend()
    #plt.show()

    EQE_list =  EQE_list * fraction_absorbed

    return EQE_list
def Find_J_0rad(energy_eV, EQE, FLUX): # require same x-axis
    q = 1.602176565 * 10 **-19
    multiplied = EQE * FLUX

    dx = np.abs(energy_eV[0] - energy_eV[1])

    #integrate
    integral = np.trapezoid(multiplied, energy_eV)#, dx = dx)

    return integral * q

#run the functions and whatnot
#EQE part
directory = Path(fr"{absorbance_directory}")
naming_system = re.compile(fr"(.+).(\d+).dpt")
dictionary = {}
for file in directory.glob("*.*.dpt"):
    name = naming_system.match(file.name).group(1)
    sample_measurement_number = naming_system.match(file.name).group(2)
    # Read tab-separated values directly with no header
    df = pd.read_csv(file, sep="\t", header=None, names=["wavenumber", "absorption"], dtype=float)
    dictionary[f"{name}_{sample_measurement_number}"] = df
wavenumber = dictionary["RRAC_12_EsOff_0"]["wavenumber"]
#print(dictionary["Control1_0"])
absorbance = dictionary["RRAC_12_EsOff_0"]["absorption"].to_numpy()

wavenumber_m = wavenumber * 100.0
x_eV = (h * c0 * wavenumber_m) / e
#print(x_eV)

absorbance = np.array([x_eV, absorbance])

EQE_list = photon_EQE(energy_eV=energy_eV, absorbance=absorbance, E_g=1.8)
BBF = blackbody_flux(energy_eV=energy_eV, T=300)
J0rad = Find_J_0rad(energy_eV=energy_eV, EQE=EQE_list, FLUX=BBF)
print(f"J0rad = {J0rad:.3}")

#now onto Jsc that we are finsihed J0rad
dictionary1 = load_data_files(directory=fr"{directory_to_simulation}")
#jsc funcitons
def jsc_preperation(dictionary, key):
    #print(dictionary.keys())
    #print(key)
    pandass = dictionary[key]
    radiation, material, thickness, no_particles, physics, source_distance = dict_param_extract(key)
    
    x = pandass["gen_gamma_energy"]
    x_sort = np.argsort(x)
    x=x[x_sort] * 10 ** 6 #convert to eV and sort

    no_bins = int(len(x) / 10)
    if no_bins == 0:
        no_bins = 1

    #check if single energy source:
    if np.max(x) == np.min(x):
        #single energy source
        binerise_x = [np.max(x)]
    else:
        #not single energy source
        binerise_x = np.linspace(np.min(x), np.max(x), int(no_bins+1))

    #bin_centreseV = 0.5 * (binerise_x[:-1] #all but last index
    #                                        + binerise_x[1:]) #all but first index. Add together and get 1st + 2nd, 2nd + 3rd, ...
    return binerise_x, pandass, radiation
def radiation_EQE(bin_centreseV, panda_key, DFT_term = 1):
    x = panda_key["gen_gamma_energy"]
    x_sort = np.argsort(x)
    x=x[x_sort] * 10 ** 6 #convert to eV and sort
    y = panda_key["charge_carrier_estimation"]
    y=y[x_sort]
    #plt.ioff()
    #plt.plot(x, y)
    #plt.show()
    #plt.close()

    no_bins = int(len(x) / 10)
    if no_bins == 0:
        no_bins = 1
    #print(bin_centreseV)

    counts_hist = np.zeros_like(bin_centreseV)
    x_sorting = np.zeros_like(bin_centreseV)
    for index, val in enumerate(x):
        differences = []
        for index_bin, val_bin in enumerate(bin_centreseV):
            differences.append(np.abs(val_bin - val))
        correct_bin = np.argmin(differences)

        counts_hist[correct_bin] += y[index]
        x_sorting[correct_bin] += 1

    #plt.plot(bin_centreseV, counts_hist)
    #plt.show()
    
    #find EQE_noDFT:
    EQE_noDFT = np.zeros_like(counts_hist)

    for index, val in enumerate(x_sorting):
        if val == 0:
            EQE_noDFT[index] = 0
        elif val != 0:
            EQE_noDFT[index] = counts_hist[index] / x_sorting[index] #charge_carriers_generated/radiation_in
    #EQE_noDFT = counts_hist / x_sorting #charge_carriers_generated/radiation_in
    #for index, val in enumerate(EQE_noDFT):
    #    if np.isnan(val):
    #        EQE_noDFT[index] = 0

    #plt.ion()
    #plt.plot(bin_centreseV, EQE_noDFT)

    #NB!!! Need to take into accound drift diffusion theory and whatnot.

    EQE = EQE_noDFT * DFT_term

    return EQE#, energy_eV
def radiation_flux_per_energy(bin_centreseV, panda_key, radiation, perov_x = 2 * 10**(-2), perov_y = 1.5 * 10**(-2)):
    bin_centreseV = np.array(bin_centreseV)
    #radiaiton_flux_list = []
    #key_list = []
    #bin_centre_list = []
    #print(panda_key)

    #radiation, material, thickness, no_particles, physics, source_distance = dict_param_extract(key)
    radiation_count_in = len(panda_key["gen_gamma_energy"])

    no_bins = int(radiation_count_in/10)
    if no_bins == 0:
        no_bins = 1

    #plt.ioff()
    #counts, bins, bars = plt.hist(panda_key["gen_gamma_energy"], bins = no_bins, density=True) #Source - https://stackoverflow.com/a/20130206 Posted by askewchan Retrieved 2026-12-18, License - CC BY-SA 3.0
    ##plt.xlabel("Generated Energy (MeV)")
    ##plt.ylabel("Counts")
    #plt.close()

    x = panda_key["gen_gamma_energy"]
    x_sort = np.argsort(x)
    x=x[x_sort] * 10 ** 6 #convert to eV and sort

    #counts_hist = np.zeros_like(bin_centreseV)
    x_sorting = np.zeros_like(bin_centreseV)
    for index, val in enumerate(x):
        differences = []
        for index_bin, val_bin in enumerate(bin_centreseV):
            differences.append(np.abs(val_bin - val))
        correct_bin = np.argmin(differences)

        #counts_hist[correct_bin] += y[index]
        x_sorting[correct_bin] += 1

    #old integration attempt
    #bin_centresMeV = 0.5 * (bins[:-1] #all but last index
    #                                + bins[1:]) #all but first index. Add together and get 1st + 2nd, 2nd + 3rd, ...
    #hist_function = np.interp(x=bin_centres, xp=bin_centres, fp=counts)
    #full_int = np.trapezoid(y=hist_function, x=bin_centres)

    #bin_centresEV = bin_centresMeV * 10 **6

    #need to check if single energy source:
    if len(bin_centreseV) == 1:
        #single energy source, bin width is zero
        bin_width = 0.1
    else:
        #not single energy source
        bin_width = bin_centreseV[1] - bin_centreseV[0]
    hist_int = np.sum(bin_width * x_sorting)

    normalised = x_sorting/hist_int
    #normalised_area = np.sum(bin_width * normalised)
    #print(f"hist)int = {hist_int}, normalised = {normalised_area}")

    #plt.plot(bin_centreseV/1000, x_sorting, label="unnormalised")
    #plt.plot(bin_centreseV/1000, normalised, label="normalised")
    #plt.legend()
    #plt.yscale("log")
    #plt.show()
    
    activity_bq = activity_list(radiation)
    #print(activity_bq)

    energy_distribution = normalised * activity_bq
    energy_distribution_per_energy_per_area = energy_distribution / (bin_centreseV * perov_x * perov_y)

        #np.interp(x=bin_centresEV, xp=bin_centresEV, fp=energy_distribution_per_energy_per_area))
    #bin_centre_list.append(bin_centresEV)
    #print(radiaiton_flux_list)
    return energy_distribution_per_energy_per_area
def Find_J_SC(energy_eV, EQE, RadiationFLUX):
    q = 1.602176565 * 10 **-19

    min_x = np.min(energy_eV)
    max_x = np.max(energy_eV)

    new_x = np.linspace(min_x, max_x, 2000)

    new_EQE = np.interp(new_x, energy_eV, EQE)
    new_FLUX = np.interp(new_x, energy_eV, RadiationFLUX)

    multiplied = new_EQE * new_FLUX

    #dx = np.abs(new_x[0] - new_x[1])

    #integrate
    integral = np.trapezoid(multiplied, new_x)#, dx = dx)
    return integral * q

bin_centreseV, pandass, radiation111 = jsc_preperation(dictionary=dictionary1, 
                                         key=filtered_key)
#print(bin_centreseV/1000)
EQE = radiation_EQE(bin_centreseV=bin_centreseV, panda_key=pandass, DFT_term=1)
#plt.plot(bin_centreseV, EQE)
radiaiton_flux_list = radiation_flux_per_energy(bin_centreseV = bin_centreseV, 
                                                                 panda_key = pandass,
                                                                 radiation=radiation111)
J_SC = Find_J_SC(energy_eV=bin_centreseV, EQE=EQE, RadiationFLUX=radiaiton_flux_list)
print(f"J_sc = {J_SC:.3}")

#Voc, Isc and FF functions
def Voc_and_FF_theory(j0rad, jsc, T=300):
    kbt = 1.3806488*10**-23 * T # J == kg m**2 / s**2
    q = 1.602176565 * 10 **-19

    V_oc = (kbt/q)*np.log((jsc/j0rad) + 1)

    voc_term = q * V_oc /kbt
    FF = (voc_term - np.log(voc_term + 0.72))/(voc_term + 1)
    return V_oc, FF
def Isc_theory(dictionary, key, dft = 1):
    q = 1.602176565 * 10 **-19
    pandass = dictionary[key]
    radiation, material, thickness, no_particles, physics, source_distance = dict_param_extract(key)

    radiation_energy = pandass["gen_gamma_energy"] #MeV
    total_input_energy = np.sum(radiation_energy) # MeV
    IEL_perov = pandass["edep"] - pandass["edep_nonion"] # MeV
    total_IEL = np.sum(IEL_perov) #MeV
    percent_absorbed = total_IEL / total_input_energy #MeV MeV^-1

    total_input_energy_eV = total_input_energy * 10 ** 6 #eV
    total_input_energy = total_input_energy_eV * q #J

    bq = activity_list(radiation) # counts s^-1
    Energy_per_count = total_input_energy/int(no_particles) # J count^-1
    power_in = Energy_per_count * bq #J per s ==W

    #alternate determine ISC
    number_charge_carriers = np.sum(pandass["charge_carrier_estimation"]) #carrier counts
    carrier_per_radiation = number_charge_carriers / int(no_particles) #carrier counts / rad counts
    assume_all_charge_collected_alternate = bq * carrier_per_radiation #carrier_counts per second
    charge_per_second = q * assume_all_charge_collected_alternate
    Isc_alternate = charge_per_second * dft
    
    Eg = bandgap_list(material_name=material)
    klein = 2.8 * Eg + 1 #eV per charge carrier
    klein = klein * q # J per charge carrrier

    assume_all_charge_collected = q * power_in * (percent_absorbed)/ klein #need to take into account dft factor
    return assume_all_charge_collected * dft, power_in, Isc_alternate
def PCE_theory(V_oc, I_sc, FF, P_in):
    P_out = V_oc * I_sc * FF
    return P_out / P_in

voc, ff = Voc_and_FF_theory(j0rad=J0rad, jsc=J_SC)
isc, P_in, iscAlt = Isc_theory(dictionary=dictionary1, key=filtered_key)
#print(isc, iscAlt)
print(f"V_oc = {voc:.3}")
print(f"I_sc = {isc:.3}")
print(f"I_sc alt = {iscAlt:.3}")
print(f"FF = {ff:.3}")
PCE_theory101 = PCE_theory(V_oc=voc, I_sc=isc, FF=ff, P_in=P_in)
PCE_theory202 = PCE_theory(V_oc=voc, I_sc=iscAlt, FF=ff, P_in=P_in)
print(f"PCE = {(PCE_theory101*100):.3}%")
print(f"PCE alt = {(PCE_theory202*100):.3}%")

input1 = input("If single energy distribution, what was the std? default is 5keV.")

input2 = input("What is the medium the particles travelled through before getting to the material? Eg:Air/Galactic etc.")

if not Path(r"D:\University\code\G4PPYY_code\PCE_simulate.csv").exists():
    csv_file = open(rf"D:\University\code\G4PPYY_code\PCE_simulate.csv", mode="w", newline="", buffering=1)
    writer = csv.writer(csv_file)
    writer.writerow(["key", "Radiation", "RadEnergy(keV)", "Perovskite", "thickness(mm)", "no.incident", "physics", "sourceDist", "incident std", "medium", "J0rad", "Jsc", "Voc", "Isc", "IscAlt", "FF", "PCE", "PCEalt"])
    writer.writerow([filtered_key, radiation, radEnergy, material, thickness, noParticles, Physics, sourceDist, input1, input2, J0rad, J_SC, voc, isc, iscAlt, ff, PCE_theory101, PCE_theory202])
else:
    csv_file = open(rf"D:\University\code\G4PPYY_code\PCE_simulate.csv", mode="a", newline="", buffering=1)
    writer = csv.writer(csv_file)
    writer.writerow([filtered_key, radiation, radEnergy, material, thickness, noParticles, Physics, sourceDist, input1, input2, J0rad, J_SC, voc, isc, iscAlt, ff, PCE_theory101, PCE_theory202])