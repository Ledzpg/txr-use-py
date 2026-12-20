import customtkinter as ctk
from tkinter import messagebox
import utils.constants
import utils.io
import utils.utils
import utils.patch
import utils.car_catalog
import utils.car_setup

ctk.set_appearance_mode("System")
ctk.set_default_color_theme("green")

class control_section(ctk.CTkFrame):
    first_run = True
    
    def __init__(self, master, **kwargs) -> None:
        super().__init__(master, **kwargs)
        self.save_dir = ''
        
        self.button_open = ctk.CTkButton(self,
                                         text="Open",
                                         command=self.button_open_callback)
        self.button_open.grid(row=0, column=0,
                              padx=20, pady=(60, 20), sticky="ew")
        
        self.button_save = ctk.CTkButton(self,
                                         text="Save",
                                         command=self.button_save_callback)
        self.button_save.grid(row=1, column=0,
                              padx=20, pady=(0, 20), sticky="ew")
        
        self.button_saveas = ctk.CTkButton(self,
                                           text="Save As...",
                                           command=self.button_saveas_callback)
        self.button_saveas.grid(row=2, column=0,
                                padx=20, pady=(0, 20), sticky="ew")
        
        self.button_apply = ctk.CTkButton(self,
                                          text="Apply Changes",
                                          command=self.button_apply_callback)
        self.button_apply.grid(row=3, column=0,
                               padx=20, pady=(0, 20), sticky="ew")
        self.button_patch = ctk.CTkButton(self,
                                          text="Patch...",
                                          command=self.button_patch_callback)
        self.button_patch.grid(row=10, column=0,
                               padx=20, pady=(0, 30), sticky="sew")
        
        # Flexible buttons
        self.button_rm_car = ctk.CTkButton(self, text="Remove Car",
                                           command=self.button_rm_car_callback)
        self.button_add_car = ctk.CTkButton(self, text="Add Car",
                                            command=self.button_add_car_callback)
        self.button_export_prst = ctk.CTkButton(self, text="Export Preset",
                                                command=self.button_export_prst_callback)
        self.button_import_prst = ctk.CTkButton(self, text="Import Preset",
                                                command=self.button_import_prst_callback)
        
        # End of buttons
        
        self.version_label = ctk.CTkLabel(self,
                                          text=f"Ver. {utils.constants.VERSION}",
                                          fg_color="transparent",
                                          text_color=("black", "white"))
        self.version_label.grid(row=8, column=0,
                                padx=20, sticky="sew")
        
        self.author_info = ctk.CTkButton(self, text="Credits",
                                        command=self.button_credits)
        self.author_info.grid(row=9, column=0,
                              padx=20, pady=(0, 20), sticky="ews")
        
        self.append_control_tooltips()
        self.grid_rowconfigure(6, weight=1)

    # Callback for open button and initiator for loading data
    def button_open_callback(self, event=None) -> None:
        IsPathValid = utils.io.get_save_file()
        if (IsPathValid):
            self.save_dir = IsPathValid
            utils.io.sav_to_json(self.save_dir)
            utils.io.load_json()
            utils.io.check_is_player_data_complete()
            self.open_act_player_data_handler()
            self.open_act_vehicle_list_handler()
            self.open_act_player_stats_handler()
        else:
            pass
        # self.open_callback_debug()

    def button_save_callback(self, event=None) -> None:
        if (self.save_dir):
            utils.io.backup_save_file(self.save_dir)
            if not self.button_apply_callback():
                return
            # utils.io.backup_save_file(self.save_dir) # TO DO HERE
            utils.io.json_to_sav(self.save_dir)
            messagebox.showinfo("Save Complete", "All change(s) has been saved!")
        else:
            messagebox.showwarning("Warning!", "Load save file first!")

    def button_saveas_callback(self, event=None) -> None:
        saveas_dir = utils.io.set_saveas_file()
        # proceed to convert the json to sav if path exist
        if (saveas_dir):
            utils.io.backup_save_file(saveas_dir)
            if not self.button_apply_callback():
                return
            utils.io.json_to_sav(saveas_dir)
            messagebox.showinfo("Save Complete", "All change(s) has been saved!")
        else:
            pass
        
    def button_apply_callback(self) -> bool:
        # Check the vehicle setup first, so a bad value cancels everything
        id = self.vehicle_list.get_last_selected_id()
        setup = self.vehicle_setup.collect() if id != 0 else None
        if setup is not None:
            try:
                utils.car_setup.normalize_setup(setup)
            except ValueError as err:
                messagebox.showerror("Vehicle Setup", f"Nothing was applied.\n\n{err}")
                return False

        # We save the player data first
        data = self.player_data.get_entry_player_data()
        utils.io.set_player_data(data)
    
        # Afterward we save the vehicle upgrade
        id = self.vehicle_list.get_last_selected_id()
        if id != 0:
            data = self.vehicle_upgrades.get_optionMenu_edit(id)
            utils.io.set_vehicle_upgrade(data, id)
            if setup is not None:
                utils.io.set_car_setup(id, setup)
        
        # Now we refresh player stats
        self.open_act_player_stats_handler()
        return True

    def button_export_prst_callback(self) -> None:
        last_data = self.vehicle_list.get_last_selected_vehicle()
        ret = utils.io.get_vehicle_preset(last_data)
        if ret:
            messagebox.showinfo("Car Preset Exported!", f"#{last_data[0]}-{last_data[1]} Preset has been exported")

    def button_import_prst_callback(self) -> None:
        last_data = self.vehicle_list.get_last_selected_vehicle()
        ret = utils.io.set_vehicle_preset(last_data)
        self.vehicle_upgrades.get_vehicle_upgrades()
        self.vehicle_setup.load()
        if ret:
            messagebox.showinfo("Car Preset Imported!", f"Preset has been applied to #{last_data[0]}-{last_data[1]}")

    def button_credits(self) -> None:
        messagebox.showinfo("Credits", f"{utils.constants.MAIN_AUTHOR}")

    def button_rm_car_callback (self) -> None:
        last_data = self.vehicle_list.get_last_selected_vehicle()
        ret = messagebox.askyesno(f"Delete #{last_data[0]} {last_data[1]}",
                            f"Are you sure to delete #{last_data[0]} {last_data[1]}?")
        if ret:
            utils.io.rm_vehicle(last_data[0])
            self.open_act_vehicle_list_handler()
            messagebox.showinfo("Car removed!", f"Car #{last_data[0]} {last_data[1]} has been removed")

    def button_add_car_callback (self) -> None:
        owned, _ = utils.io.get_car_list()
        picker = utils.utils.CarPickerDialog(
            self,
            cars=utils.car_catalog.catalog(),
            owned=owned,
            title="Select Cars",
        )
        if not picker.result:
            return

        action, codes = picker.result
        if action == "dealer":
            added = utils.io.unlock_dealer_cars(codes)
            messagebox.showinfo("Dealership",
                                f"{added} car(s) unlocked in the dealership"
                                f" ({len(codes) - added} already available).")
            return

        for chassis in codes:
            count = utils.io.get_player_car_count()
            count = utils.io.increment_player_car_count(count)
            utils.io.add_vehicles(count, chassis)
        self.open_act_vehicle_list_handler()
        messagebox.showinfo("New Car",
                            f"{len(codes)} car(s) added to your garage!")
    
    def button_patch_callback(self) -> None:
        if self.save_dir:
            utils.patch.load_json_patches()
            # patch_data = utils.patch.get_save_patch_status()

            checkboxes = utils.utils.CheckboxDialog(
                self,
                title="Select Patches...",
                description="Select appropriate patches for your save game:",
                options=utils.patch_constants.PATCH_DESC,
                width=480,
                height=360,
            )

            user_patch_req = checkboxes.result
            if user_patch_req:
                # utils.patch.set_patch_value_int(user_patch_req)
                utils.patch.patch_handler(user_patch_req, utils.patch.PATCH_FUNCS)
            utils.io.load_json()
        else:
            messagebox.showwarning("Warning!", "Load save file first!")

    # ----- Wrapper and Misc methods here ----- #
    # Wrapper for Player Data (tabbed) main task displayer
    def open_act_player_data_handler(self) -> None:
        self.player_data.update_player_data()

    # Wrapper for Vehicle List main task displayer
    def open_act_vehicle_list_handler(self) -> None:
        self.vehicle_list.get_vehicle_list()

    # Wrapper for Player Stats (Righternmost) main task displayer
    def open_act_player_stats_handler(self) -> None:
        self.player_stats.get_player_data()

    def open_callback_debug(self) -> None:
        utils.io.load_json()
        utils.io.check_is_player_data_complete()
        self.open_act_player_data_handler()
        self.open_act_vehicle_list_handler()
        self.open_act_player_stats_handler()

    def append_control_tooltips(self) -> None:
        utils.utils.ToolTip(self.button_open, "(O)pen a save file... (CTRL+O)")
        utils.utils.ToolTip(self.button_save, "(S)ave current file (CTRL+S)")
        utils.utils.ToolTip(self.button_saveas, "Save current file as... (CTRL+Shift+S)")
        utils.utils.ToolTip(self.button_apply, "Apply current edit")
        utils.utils.ToolTip(self.button_rm_car, "Remove selected car from garage")
        utils.utils.ToolTip(self.button_add_car, "Add car into garage")
        utils.utils.ToolTip(self.button_export_prst, "Export current selected car preset as file")
        utils.utils.ToolTip(self.button_import_prst, "Import car preset file to current selected car")

    # Method handler for showing last selected
    def show_last_selected(self) -> None:
        last_data = self.vehicle_list.get_last_selected_vehicle()

        if (last_data[0] == 0):
            self.label_action.destroy()
            del self.last_selected_text
            self.button_action.destroy()
            self.first_run = True

        if (self.first_run == True and last_data[0] != 0):
            self.init_last_selected(last_data[0], last_data[1])
        elif (self.first_run == False and last_data[0] != 0):
            self.last_selected_text = ctk.StringVar()
            self.last_selected_text.set(f"#{last_data[0]} {last_data[1]}")
            self.button_action.configure(textvariable=self.last_selected_text)
    
    # This method used for displaying the initial, below method used for updating and control
    def init_last_selected(self, last_selected, last_name) -> None:
        self.label_action = ctk.CTkLabel(self, text="Last selected:")
        self.label_action.grid(row=6, column=0, padx=20,
                               pady=(20, 0), sticky="sew")
        self.last_selected_text = ctk.StringVar()
        self.last_selected_text.set(f"#{last_selected} {last_name}")
        self.button_action = ctk.CTkButton(self, textvariable=self.last_selected_text,
                                           width=100, state="disabled",
                                           text_color_disabled="white")
        self.button_action.grid(row=7, column=0, padx=20, pady=(10, 20), sticky="sew")
        self.first_run = False

    # Wrapper caller from main
    def show_car_rm_add(self) -> None:
        self.button_rm_car.grid(row=4, column=0,
                       padx=20, pady=(10, 20), sticky="ew")
        self.button_add_car.grid(row=5, column=0,
                       padx=20, pady=(0, 20), sticky="ew")
        
    def hide_car_rm_add(self) -> None:
        self.button_rm_car.grid_forget()
        self.button_add_car.grid_forget()
        
    def show_preset_io(self) -> None:
        self.button_export_prst.grid(row=4, column=0,
                       padx=20, pady=(10, 20), sticky="ew")
        self.button_import_prst.grid(row=5, column=0,
                       padx=20, pady=(0, 20), sticky="ew")
    
    def hide_preset_io(self) -> None:
        self.button_export_prst.grid_forget()
        self.button_import_prst.grid_forget()

class tabs_section(ctk.CTkFrame):
    def __init__(self, master, **kwargs) -> None:
        super().__init__(master, **kwargs)
        self.grid(row=0, column=0, sticky="nsew")
        self.grid_columnconfigure(0, weight=1)


class player_data_tab(ctk.CTkFrame):
    def __init__(self, master, **kwargs) -> None:
        super().__init__(master, **kwargs)

        self.grid(row=0, column=0, sticky="nsew")
        
    # For deconstruct widgets
    def clean_player_data(self) -> None:
        for widget in self.winfo_children():
            widget.destroy()
        del self.player_data
    
    def update_player_data(self) -> None:
        FLAG = utils.io.PLAYER_DATA_FLAG.R
        self.player_data = utils.io.get_player_data(FLAG)
        
        self.grid_columnconfigure(0, weight=1)
        self.entries = []
        self.labels = []
        
        for i, field in enumerate(utils.constants.PLAYER_STRINGS, start=0):  # Start from row 1
            self.label = ctk.CTkLabel(self, text=field + ":")
            self.label.grid(row=i, column=0, padx=10,
                            pady=(5,0), sticky="w")
            
            if i in {0, 1, 2, 8}:
                self.entry = ctk.CTkEntry(self, width=200,
                                          placeholder_text=f"{self.player_data[i]:,}")
            else:
                self.entry = ctk.CTkEntry(self, width=200,
                                          placeholder_text=self.player_data[i])
            self.entry.grid(row=i, column=1, padx=(20,0),
                            pady=(5,0), sticky="e")
            
            self.entries.append(self.entry)
            self.labels.append(self.label)
            
        self.append_player_data_tooltips()

    def get_entry_player_data(self) -> list:
        value = []

        # This one handy for checking whether it's empty or not for later
        checker = 0
        for i, entry in enumerate(self.entries):
            temp_value = entry.get()
            if ',' in temp_value or '.' in temp_value and i != 8:
                temp_value = temp_value.replace(',', '') \
                                       .replace('.', '')
                value.append(temp_value)
            else:
                temp_value = temp_value.replace(',', '')
                value.append(temp_value)
            checker += value[i].__sizeof__()

        value.append(checker)
        return value
    
    def get_org_player_data(self) -> list[int | float]:
        return self.player_data
    
    def append_player_data_tooltips(self) -> None:
        for i, player_tooltips in enumerate(utils.constants.STR_TT_PLYR_CONST):
            utils.utils.ToolTip(self.entries[i], player_tooltips)
            utils.utils.ToolTip(self.labels[i], player_tooltips)

class vehicle_list_tab(ctk.CTkScrollableFrame):
    # variable to store the buttons
    buttons = []
    selected_button = None
    identifiers = None

    def __init__(self, master, **kwargs):
        super().__init__(master, **kwargs)

        self.grid(row=0, column=0, sticky="nsew")
        master.grid_columnconfigure(0, weight=1)
        master.grid_rowconfigure(0, weight=1)

        # Label and Entry placeholder
        self.equipped_car = ctk.CTkLabel(self, text=f"Load Save File First!")
        self.equipped_car.grid(row=0, column=0, padx=10, pady=(5,0), sticky="ew")
    
    # For deconstruct placeholder label and previous entries
    def clean_widget(self) -> None:
        for widget in self.winfo_children():
            widget.destroy()
        self.buttons = []
    
    # Method to request vehicle data and display the list to the GUI element
    def get_vehicle_list(self) -> None:
        self.clean_widget()
        self.car_names, self.car_ids = utils.io.get_car_list()

        # We make tuple out of car_names, and car_ids
        identifiers = list(zip(self.car_names, self.car_ids))

        # We displaying the GUI element here
        for idx, (self.car_names, self.car_ids) in enumerate(identifiers):
            button = ctk.CTkButton(self, text=f"#{self.car_ids} {self.car_names}",
                                   fg_color="transparent", width=240,
                                   text_color=[("#000000"),("#ffffff")],
                                   font=ctk.CTkFont("Arial", 14), border_width=2,
                                   border_color=ctk.ThemeManager.theme["CTkButton"]["fg_color"],
                                   command=lambda b=idx, id=self.car_ids,
                                   name=self.car_names: self.button_callback(b, id, name))
            button.pack(pady=6)
            self.buttons.append(button)

    # Button callback to check last selected vehicle ids
    def button_callback(self, button, id, name) -> None:
        self.last_car_id = id
        self.last_car_name = name

        # If a button is already selected, reset its color
        if (self.selected_button == button):
            # Deselect
            self.buttons[self.selected_button].configure(fg_color="transparent")
            self.selected_button = None
            self.last_car_id = 0
            self.last_car_name = "None"
        else:
            try:
                self.buttons[self.selected_button].configure(fg_color="transparent")
            except:
                self.selected_button = None
                pass
            
            self.buttons[button].configure(fg_color=ctk.ThemeManager.theme["CTkButton"]["fg_color"])  # Change to your desired highlight color
            self.selected_button = button

        # Update UI element in Control frame, and Vehicle Upgrades attribute
        self.control_frame.show_last_selected()
        self.vehicle_upgrades.get_vehicle_upgrades()
        self.vehicle_setup.load()
        
        # Print the button's unique ID to the console
        # print(f"Button clicked: ID {id}")

    # Getter for selected car id and chassic code
    def get_last_selected_vehicle(self) -> list[str | int]:
        return list((self.last_car_id, self.last_car_name))
    
    # Getter for selected car id only!
    def get_last_selected_id(self) -> int:
        try:
            self.last_car_id
        except AttributeError:
            self.last_car_id = 0  # We print 0 to identify that we haven't selected the car
        
        return self.last_car_id    

class vehicle_upgrade_tab(ctk.CTkFrame):
    def __init__(self, master, **kwargs) -> None:
        super().__init__(master, **kwargs)

        self.grid(row=0, column=0, sticky="nsew")
        master.grid_columnconfigure(0, weight=1)
        master.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(1, weight=1)

    def clean_widget(self) -> None:
        for widget in self.winfo_children():
            widget.destroy()

    # Wrapper method for external class usage
    def get_vehicle_upgrades(self) -> None:
        id = self.vehicle_list.get_last_selected_id()
        if (id != 0):
            data = utils.io.get_selected_car_upgrades(id)
            self.clean_widget()
            self.levels = []
            self.set_vehicle_upgrades(data)
        elif (id == 0):
            self.clean_widget()
    
    # Getter for current OptionMenu values
    def get_optionMenu_edit(self, id) -> list:
        # First we check whether user has selected car or not
        if (id != 0):
            data = []
            # We get the levels var to get each OptionMenu values
            for i, option_menu in enumerate(self.levels):
                value = option_menu.get()
                if i == 15: # Input sanitation for mileages
                    value = value.replace(',', '')
                data.append(value)

            return data

    # This method used for displaying to GUI element
    def set_vehicle_upgrades(self, data) -> None:
        # Loop to create Labels and OptionMenus
        width=200
        for i, field in enumerate(utils.constants.UPGRADES_STRINGS):
            self.label = ctk.CTkLabel(self, text=field)
            self.label.grid(row=i, column=0, padx=10, pady=5, sticky="w")

        # Dynamically set the value based off data from JSON; need several ifs
            if i in range(0,3):
                # Chassis code, Engine Swap, Aura
                self.option_menu = ctk.CTkEntry(self, width=width, placeholder_text=data[i])
                self.option_menu.grid(row=i, column=1, padx=10, pady=(5,0), sticky="e")

            elif i == 3:
                # Engine PU
                self.option_var = ctk.StringVar(value=utils.constants.LEVEL_STRINGS[data[i]])
                self.option_menu = ctk.CTkOptionMenu(self, width=width,
                                                     values=utils.constants.LEVEL_STRINGS,
                                                     variable=self.option_var)
                self.option_menu.grid(row=i, column=1, padx=10, pady=(5,0), sticky="e")
            
            elif i in {4,5}:
                # Intake, Exhaust
                self.option_var = ctk.StringVar(value=utils.constants.LEVEL_STRINGS[data[i]])
                self.option_menu = ctk.CTkOptionMenu(self, width=width,
                                                     values=utils.constants.LEVEL_EXH_INTK,
                                                     variable=self.option_var)
                self.option_menu.grid(row=i, column=1, padx=10, pady=(5,0), sticky="e")
            
            elif i in range(6, 13):
                # Most of Handling
                self.option_var = ctk.StringVar(value=utils.constants.LEVEL_STRINGS[data[i]])
                self.option_menu = ctk.CTkOptionMenu(self, width=width,
                                                     values=utils.constants.LEVEL_HANDLINGS,
                                                     variable=self.option_var)
                self.option_menu.grid(row=i, column=1, padx=10, pady=(5,0), sticky="e")
            
            elif i in {13, 14}:
                # LSD and Nitro
                self.option_var = ctk.StringVar(value=utils.constants.LEVEL_STRINGS[data[i]])
                self.option_menu = ctk.CTkOptionMenu(self, width=width,
                                                     values=utils.constants.LEVEL_MISC,
                                                     variable=self.option_var)
                self.option_menu.grid(row=i, column=1, padx=10, pady=(5,0), sticky="e")
            
            elif i == 15:
                # Car' mileage entry
                self.option_menu = ctk.CTkEntry(self, width=width, placeholder_text=data[i])
                self.option_menu.grid(row=i, column=1, padx=10, pady=(5,0), sticky="e")
            
            # Store OptionMenu selections (for later)
            self.levels.append(self.option_menu)
        self.append_veh_up_tooltip()
    
    def append_veh_up_tooltip(self) -> None:
        utils.utils.ToolTip(self.levels[0], "Vehicle's Chassis Code/ID. Used for body swap.\n"
                                           "Check repository wiki for valid internal IDs/Chassis code.")
        utils.utils.ToolTip(self.levels[1], "Vehicle's Engine.\n"
                                           "To revert into original Engine, rename it as None, or same as Chassis code.\n"
                                           "Check repository wiki for valid Engine code.")
        utils.utils.ToolTip(self.levels[2], "Vehicle's Aura.\n"
                                           "Check repository wiki for valid Aura ID.")
        utils.utils.ToolTip(self.levels[15], "Your vehicle mileages.\n"
                                            "Should write the decimal using period/dot (.)")
        
class vehicle_setup_tab(ctk.CTkScrollableFrame):
    """Per-car setup: plate, paint, suspension, gearing, tires and brakes."""

    def __init__(self, master, **kwargs) -> None:
        super().__init__(master, **kwargs)

        self.grid(row=0, column=0, sticky="nsew")
        master.grid_columnconfigure(0, weight=1)
        master.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(1, weight=1)

        self.loaded_id = 0
        self.vars = {}
        self.show_message("Select a car in 'Vehicles List' first.")

    def clean_widget(self) -> None:
        for widget in self.winfo_children():
            widget.destroy()
        self.vars = {}
        self.loaded_id = 0

    def show_message(self, text: str) -> None:
        self.clean_widget()
        ctk.CTkLabel(self, text=text).grid(row=0, column=0, columnspan=2, padx=10, pady=10)

    # ----- Building blocks -----
    def _section(self, title: str) -> None:
        self._row += 1
        ctk.CTkLabel(self, text=title, font=ctk.CTkFont(weight="bold")).grid(
            row=self._row, column=0, columnspan=2, padx=10, pady=(14, 2), sticky="w")

    def _entry(self, name: str, label: str, value, width: int = 120) -> ctk.StringVar:
        self._row += 1
        ctk.CTkLabel(self, text=label).grid(row=self._row, column=0, padx=10, pady=3, sticky="w")
        var = ctk.StringVar(value=str(value))
        ctk.CTkEntry(self, textvariable=var, width=width).grid(
            row=self._row, column=1, padx=10, pady=3, sticky="e")
        self.vars[name] = var
        return var

    def _option(self, name: str, label: str, values, value, width: int = 160) -> None:
        self._row += 1
        ctk.CTkLabel(self, text=label).grid(row=self._row, column=0, padx=10, pady=3, sticky="w")
        var = ctk.StringVar(value=str(value))
        ctk.CTkComboBox(self, values=list(values), variable=var, width=width,
                        state="readonly").grid(row=self._row, column=1, padx=10, pady=3, sticky="e")
        self.vars[name] = var

    def _switch(self, name: str, label: str, value: bool) -> None:
        self._row += 1
        var = ctk.BooleanVar(value=bool(value))
        ctk.CTkSwitch(self, text=label, variable=var).grid(
            row=self._row, column=0, columnspan=2, padx=10, pady=3, sticky="w")
        self.vars[name] = var

    def _color(self, name: str, label: str, value: str) -> None:
        self._row += 1
        ctk.CTkLabel(self, text=label).grid(row=self._row, column=0, padx=10, pady=3, sticky="w")
        holder = ctk.CTkFrame(self, fg_color="transparent")
        holder.grid(row=self._row, column=1, padx=10, pady=3, sticky="e")
        var = ctk.StringVar(value=value)
        swatch = ctk.CTkLabel(holder, text="", width=28, height=22, corner_radius=4, fg_color=value)
        swatch.pack(side="left", padx=(0, 6))
        ctk.CTkEntry(holder, textvariable=var, width=90).pack(side="left", padx=(0, 6))

        def refresh(*_):
            text = var.get().strip()
            if len(text) == 7 and text.startswith("#"):
                try:
                    swatch.configure(fg_color=text)
                except Exception:
                    pass

        def pick():
            from tkinter import colorchooser
            chosen = colorchooser.askcolor(color=var.get(), title=label)[1]
            if chosen:
                var.set(chosen)

        var.trace_add("write", refresh)
        ctk.CTkButton(holder, text="Pick", width=46, command=pick).pack(side="left")
        self.vars[name] = var

    # ----- Load / collect -----
    def load(self) -> None:
        id = self.vehicle_list.get_last_selected_id()
        setup = utils.io.get_car_setup(id) if id != 0 else None
        if setup is None:
            self.show_message("Select a car in 'Vehicles List' first.")
            return

        self.clean_widget()
        self.loaded_id = id
        self._row = -1
        cs = utils.car_setup

        self._section("Gearing")
        gears = setup["gears"]
        self._row += 1
        ctk.CTkLabel(self, text=f"Number of gears: {gears['count']} (cannot be changed)").grid(
            row=self._row, column=0, columnspan=2, padx=10, pady=3, sticky="w")
        for i, ratio in enumerate(gears["ratios"], start=1):
            self._entry(f"gear{i}", f"Gear {i}", ratio)
        self._entry("final", "Final gear", gears["final"])
        self._entry("reverse", "Reverse gear", gears["reverse"])

        self.setting_keys = []
        shown = None
        for section, key, label in cs.SETTING_FIELDS:
            if key not in setup["settings"]:
                continue
            if section != shown:
                self._section(section)
                shown = section
            self._entry(f"set_{key}", label, setup["settings"][key])
            self.setting_keys.append(key)

        self._section("Tires")
        tires = setup["tires"]
        for side in ("front", "rear"):
            self._option(f"tire_{side}_type", f"{side.title()} tire compound",
                         cs.TIRE_TYPES, tires[f"{side}_type"], width=120)
            for key, label in cs.TIRE_FIELDS:
                self._entry(f"tire_{side}_{key}", f"{side.title()} {label.lower()}", tires[side][key])

        self._section("Brake discs")
        for side in ("front", "rear"):
            for key, label in cs.BRAKE_FIELDS:
                self._entry(f"brake_{side}_{key}", f"{side.title()} {label.lower()}",
                            setup["brakes"][side][key])

        self._section("Paint")
        paint = setup["paint"]
        self._switch("genuine", "Use factory color (turn off to use the custom colors below)", paint["genuine"])
        self._entry("main_index", "Factory body color index", paint["main_index"])
        self._entry("sub_index", "Factory sub color index (-1 = none)", paint["sub_index"])
        for slot, title in (("main", "Custom main color"), ("sub", "Custom sub color")):
            self._switch(f"{slot}_enabled", f"{title}: enabled", paint[slot]["enabled"])
            self._color(f"{slot}_color", f"{title}", paint[slot]["color"])
            self._entry(f"{slot}_metal", f"{title}: metallic (0-1)", paint[slot]["metal"])
            self._entry(f"{slot}_matte", f"{title}: matte (0-1)", paint[slot]["matte"])

        self._section("License plate")
        plate = setup["plate"]
        self._option("plate_area", "Area", cs.PLATE_AREAS, plate["area"], width=200)
        for key, label in cs.PLATE_NUMBERS:
            self._entry(f"plate_{key}", label, plate[key])

        self._row += 1
        ctk.CTkLabel(self, justify="left", text_color="gray",
                     text="The game's own limits for these values are not checked here.\n"
                          "Keep values close to what the game menus allow.\n"
                          "Use Apply (or Save) to write the changes.").grid(
            row=self._row, column=0, columnspan=2, padx=10, pady=(14, 6), sticky="w")

    def collect(self) -> dict | None:
        """Current form values (text as typed), or None if no car is loaded."""
        if not self.loaded_id or not self.vars:
            return None
        v = {name: var.get() for name, var in self.vars.items()}
        cs = utils.car_setup
        count = len([n for n in v if n.startswith("gear") and n[4:].isdigit()])
        paint = {"genuine": v["genuine"], "main_index": v["main_index"], "sub_index": v["sub_index"]}
        for slot in ("main", "sub"):
            paint[slot] = {"enabled": v[f"{slot}_enabled"], "color": v[f"{slot}_color"],
                           "metal": v[f"{slot}_metal"], "matte": v[f"{slot}_matte"]}
        return {
            "settings": {key: v[f"set_{key}"] for key in self.setting_keys},
            "gears": {"ratios": [v[f"gear{i}"] for i in range(1, count + 1)],
                      "final": v["final"], "reverse": v["reverse"]},
            "plate": {"area": v["plate_area"], **{k: v[f"plate_{k}"] for k, _ in cs.PLATE_NUMBERS}},
            "paint": paint,
            "tires": {
                "front_type": v["tire_front_type"], "rear_type": v["tire_rear_type"],
                **{side: {k: v[f"tire_{side}_{k}"] for k, _ in cs.TIRE_FIELDS} for side in ("front", "rear")},
            },
            "brakes": {side: {k: v[f"brake_{side}_{k}"] for k, _ in cs.BRAKE_FIELDS}
                       for side in ("front", "rear")},
        }

class status_section(ctk.CTkFrame):
    def __init__(self, master, **kwargs) -> None:
        super().__init__(master, **kwargs)

    # For deconstruct placeholder label and previous entries
    def update_player_data(self) -> None:
        for widget in self.winfo_children():
            widget.destroy()

    # We get the data and prepare to display it on the UI element
    def get_player_data(self) -> None:
        FLAG = utils.io.PLAYER_DATA_FLAG.R
        self.update_player_data()
        
        # Get JSON data from Backend
        player_data = utils.io.get_player_data(FLAG)

        self.stats_title = ctk.CTkLabel(self, text="Player Stats", fg_color="transparent",
                                        anchor="center", font=ctk.CTkFont(size=16, weight="bold"))
        self.stats_title.grid(row=0, column=0, columnspan=2, padx=20, pady=(0, 10), sticky="ew")
        self.grid_columnconfigure(1, weight=1)

        for i, value in enumerate(utils.constants.STATUS_STRINGS, start=0):
            stats = ctk.CTkLabel(self, text=value, fg_color="transparent", width=120, anchor="w")
            stats.grid(row=(i+1), column=0, padx=10, sticky="w")
            
            # If conditional for formatting purposes
            if i in {0, 1, 2}:
                stats_value = ctk.CTkLabel(self, text=f"{player_data[i]:,}",
                                           fg_color="transparent")
            elif (i == 8):
                stats_value = ctk.CTkLabel(self, text=f"{player_data[i]:,} km",
                                           fg_color="transparent")
            elif (i == 11):
                stats_value = ctk.CTkLabel(self, text=f"{len(self.vehicle_list.buttons)}",
                                           fg_color="transparent")
            else:
                stats_value = ctk.CTkLabel(self, text=player_data[i],
                                           fg_color="transparent")

            stats_value.grid(row=(i+1), column=1, padx=10, sticky="w")

class App(ctk.CTk):
    def __init__(self):
        super().__init__()

        # Set window attributes
        self.title("Tokyo Xtreme Racer - Save Editor")
        self.iconbitmap('./app.ico')
        self.geometry(f"{860}x{720}")

        # Bootstrap things
        utils.io.check_tmp_exist()
        utils.io.set_default_start_dir()
        utils.io.set_default_backup_dir()

        # Adjust rows and columns
        self.grid_columnconfigure(2, weight=1)

        # create TabView
        self.tab_view = ctk.CTkTabview(self, command=self.on_tab_change, width=360)
        self.tab_view.grid(row=0, rowspan=4, column=1, padx=10,
                           pady=(5,10), sticky="nsew")
        
        # Add player status section
        self.player_stats = status_section(self, width=200)
        self.player_stats.grid(row=0, rowspan=4, column=2, padx=(0, 10),
                               pady=(10, 10),sticky="nsew")
        self.grid_rowconfigure(3, weight=1)

        # Control frame
        self.control_frame = control_section(self, width=160)
        self.control_frame.grid(row=0, rowspan=4, column=0, sticky="ns")

        # Prepares tab
        # Player data tab
        self.player_data_tab = self.tab_view.add("Player Data")
        self.player_data = player_data_tab(self.player_data_tab)

        # Vehicles list tab
        self.vehicle_list_tab = self.tab_view.add("Vehicles List")
        self.vehicle_list = vehicle_list_tab(self.vehicle_list_tab)

        # Vehicles upgrade
        self.vehicle_upgrades_tab = self.tab_view.add("Vehicle Upgrades")
        self.vehicle_upgrades = vehicle_upgrade_tab(self.vehicle_upgrades_tab)

        # Vehicle setup (plate, paint, suspension, gearing, tires, brakes)
        self.vehicle_setup_tab = self.tab_view.add("Vehicle Setup")
        self.vehicle_setup = vehicle_setup_tab(self.vehicle_setup_tab)

        # We set controllers & keybinds here
        self.set_controller()
        self.set_keybind()

    def set_controller(self):
        # Tabs
        self.player_data.control_frame = self.control_frame
        self.vehicle_list.control_frame = self.control_frame
        self.vehicle_upgrades.control_frame = self.control_frame
        self.vehicle_setup.control_frame = self.control_frame

        self.player_stats.control_frame = self.control_frame
        self.player_stats.vehicle_list = self.vehicle_list

        # Tab with Tab
        self.vehicle_list.vehicle_upgrades = self.vehicle_upgrades
        self.vehicle_upgrades.vehicle_list = self.vehicle_list
        self.vehicle_list.vehicle_setup = self.vehicle_setup
        self.vehicle_setup.vehicle_list = self.vehicle_list
        
        # Reference for control_frame
        self.control_frame.player_data = self.player_data
        self.control_frame.vehicle_list = self.vehicle_list
        self.control_frame.vehicle_upgrades = self.vehicle_upgrades
        self.control_frame.vehicle_setup = self.vehicle_setup
        self.control_frame.tab_view = self.tab_view

        self.control_frame.player_stats = self.player_stats

    def set_keybind(self):
        # We set both the lower and upper case in case capslock on or off
        # CTRL + S; for Save
        self.bind('<Control-s>', self.control_frame.button_save_callback)
        self.bind('<Control-S>', self.control_frame.button_save_callback)

        # CTRL + SHIFT + S; for Save As
        self.bind('<Control-Shift-s>', self.control_frame.button_saveas_callback)
        self.bind('<Control-Shift-S>', self.control_frame.button_saveas_callback)

        # CTRL + O; for Open
        self.bind('<Control-o>', self.control_frame.button_open_callback)
        self.bind('<Control-O>', self.control_frame.button_open_callback)

    def on_tab_change(self):
        current_tab = self.tab_view.get()
        if current_tab == "Vehicles List":
            self.control_frame.hide_preset_io()
            self.control_frame.show_car_rm_add()
        if current_tab == "Vehicle Upgrades":
            self.control_frame.hide_car_rm_add()
            self.control_frame.show_preset_io()
        if current_tab == "Vehicle Setup":
            self.control_frame.hide_car_rm_add()
            self.control_frame.hide_preset_io()
        if current_tab == "Player Data":
            self.control_frame.hide_car_rm_add()
            self.control_frame.hide_preset_io()

app = App()
app.mainloop()