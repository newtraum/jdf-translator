import json, ctypes, tkinter as tk
from tkinter import messagebox
from pathlib import Path
import keyboard

APP = "JDF TRANSLATOR 1.0"
CFG = Path.home() / "AppData" / "Roaming" / "JDF TRANSLATOR" / "settings.json"
OLD_CFG = Path.home() / "AppData" / "Roaming" / "MIXTYPE" / "settings.json"
DEFAULT = {"в":"v","з":"z","с":"s","н":"n","р":"r","а":"a","е":"e","к":"k","м":"m","о":"o","т":"t","х":"x","д":"d","л":"l"}
LOCKED = {"б","ы","и","п","у"}

class App:
    def __init__(self, root):
        self.root=root; self.root.title(APP); self.root.geometry("540x610"); self.root.resizable(False,False)
        self.root.configure(bg="black")
        self.enabled=False; self.mapping=DEFAULT.copy(); self.hooks=[]; self.injecting=False
        self.load()
        # "у" must remain Cyrillic even if it exists in an older settings file.
        self.mapping.pop("у", None)
        self.status=tk.StringVar()
        self._ui(); self._status()
        self.install_hooks()  # Hooks are installed only when JDF TRANSLATOR is enabled.
        self.hotkey_handle = keyboard.add_hotkey("F8", self.toggle)
        self.root.protocol("WM_DELETE_WINDOW", self.close)

    def load(self):
        try:
            config_path = CFG if CFG.exists() else OLD_CFG
            d=json.loads(config_path.read_text(encoding="utf-8"))
            self.enabled=bool(d.get("enabled",False))
            # Add newly introduced default mappings to an older settings file.
            self.mapping = DEFAULT.copy()
            self.mapping.update(dict(d.get("mapping", {})))
        except Exception: pass

    def save(self, mapping=None):
        CFG.parent.mkdir(parents=True,exist_ok=True)
        CFG.write_text(json.dumps({"enabled":self.enabled,"mapping":self.mapping if mapping is None else mapping},ensure_ascii=False,indent=2),encoding="utf-8")
        self.status.set("Nastroйkи soxranenы")

    def _ui(self):
        self.icon = tk.PhotoImage(data=ICON)
        self.root.iconphoto(True, self.icon)
        self.logo = tk.PhotoImage(data=MARK)
        self.page = tk.Canvas(self.root, width=540, height=610, bg="black", highlightthickness=0)
        self.page.pack()
        p = self.page
        self.editing = False
        p.create_text(32, 40, text="JDF", fill="#ff202c", font=("Arial",-23,"bold"), anchor="w")
        p.create_text(81, 40, text="TRANSLATOR", fill="white", font=("Arial",-23,"bold"), anchor="w")
        p.create_line(32,76,508,76,fill="#30292b")
        self.dot = p.create_oval(389,36,397,44,outline="",fill="#888888")
        self.state = p.create_text(409,40,anchor="w",fill="#cccccc",font=("Arial",-13,"bold"))
        for x,dx in [(33,14),(507,-14)]:
            for y,dy in [(108,14),(391,-14)]:
                p.create_line(x+dx,y,x,y,x,y+dy,fill="#852329",width=2,tags="art")
        p.create_image(270,250,image=self.logo,tags="art")
        self.notice = p.create_text(270,411,fill="#c9bfc0",font=("Arial",-13))
        self.status.trace_add("write",lambda *_: p.itemconfigure(self.notice,text=self.status.get()))
        self.toggle_btn = self._button(32,432,476,66,"VКLЮЧИТЬ NАХ",self.toggle,True)
        self.edit_btn = self._button(32,510,476,47,"Redaktor zamen    +",self._switch)
        p.create_text(32,583,text="F8   /   Пereklючиtь reжиm",anchor="w",fill="#aaa4a6",font=("Arial",-13))
        p.create_text(508,583,text="v1.0",anchor="e",fill="#aaa4a6",font=("Arial",-13))
        self.panel = tk.Frame(p,bg="black")
        tk.Label(self.panel,text="Redaktor zamen",bg="black",fg="white",
                 font=("Arial",-21,"bold")).pack(anchor="w")
        tk.Label(self.panel,text="Sиmvol -> zamena      /      Odna пara na strokу",bg="black",
                 fg="#c2b9ba",font=("Arial",-14)).pack(anchor="w",pady=(4,12))
        box = tk.Frame(self.panel,bg="#100d0e")
        box.pack(fill="both",expand=True)
        self.editor = tk.Text(box,bg="#100d0e",fg="white",insertbackground="#ff2630",
            selectbackground="#a50c16",font=("Consolas",-17),relief="flat",height=6,width=30,
            padx=14,pady=10,wrap="none",highlightthickness=0,undo=True)
        scroll = tk.Scrollbar(box,command=self.editor.yview)
        scroll.pack(side="right",fill="y")
        self.editor.config(yscrollcommand=scroll.set)
        self.editor.pack(side="left",fill="both",expand=True)
        self.put_map()
        self.actions = [
            self._button(32,432,196,62,"Пrиmenиtь zamenы",self.apply),
            self._button(238,432,158,62,"Soxranиtь",lambda: self.apply(save_only=True)),
            self._button(406,432,102,62,"Sбrosиtь",self.reset)]
        for btn in self.actions:
            btn.place_forget()

    def _button(self,x,y,w,h,label,command,main=False):
        color = "#de0c19" if main else "#a50c17"
        btn = tk.Button(self.page,text=label,command=command,bg=color,fg="white",
                        activebackground="#920510",activeforeground="white",cursor="hand2",
                        relief="flat",borderwidth=0,highlightthickness=0,
                        font=("Arial",-21 if main else -15,"bold"))
        btn.pos = dict(x=x,y=y,width=w,height=h)
        btn.place(**btn.pos)
        btn.bind("<Enter>",lambda event: btn.configure(bg="#fa1926" if main else "#ce101c"))
        btn.bind("<Leave>",lambda event: btn.configure(bg=color))
        return btn

    def _switch(self):
        self.editing = not self.editing
        self.status.set("")
        if self.editing:
            self.page.itemconfigure("art",state="hidden")
            self.toggle_btn.place_forget()
            self.panel.place(x=32,y=95,width=476,height=298)
            for btn in self.actions:
                btn.place(**btn.pos)
            self.edit_btn.configure(text="Na гlavnую")
        else:
            self.panel.place_forget()
            for btn in self.actions:
                btn.place_forget()
            self.page.itemconfigure("art",state="normal")
            self.toggle_btn.place(**self.toggle_btn.pos)
            self.edit_btn.configure(text="Redaktor zamen    +")

    def put_map(self):
        self.editor.delete("1.0","end")
        self.editor.insert("1.0","\n".join(f"{k} -> {v}" for k,v in sorted(self.mapping.items())))

    def apply(self, save_only=False):
        new = {}
        for i, line in enumerate(self.editor.get("1.0", "end").splitlines(), 1):
            line = line.strip()
            if not line or line.startswith("#"):
                continue

            # "->" is the preferred separator because it allows "=" itself
            # to be used as a source symbol. Old "a=b" rows remain supported.
            if "->" in line:
                k, v = [part.strip() for part in line.split("->", 1)]
            elif "=" in line:
                k, v = [part.strip() for part in line.split("=", 1)]
            else:
                messagebox.showerror(
                    "Oшибka",
                    f"Stroka {i}: иsпolьzуй фormat иstoчnиk -> zamena"
                )
                return

            if len(k) != 1 or not v:
                messagebox.showerror(
                    "Oшибka",
                    f"Stroka {i}: sleva dolжen быtь odиn sиmvol, sпrava — zamena"
                )
                return

            if k.isalpha() and k.lower() in LOCKED:
                messagebox.showerror(
                    "Zaщищёnnый sиmvol",
                    f"Буkva {k} zaщищena и ne moжet zamenяtьsя"
                )
                return

            # Normalize letters to lowercase; keep punctuation exactly as entered.
            key = k.lower() if k.isalpha() else k
            if key in new:
                messagebox.showerror("Пovtor", f"Sиmvol {k} уkazan neskolьko raz")
                return
            new[key] = v

        if save_only:
            self.save(new)
            return
        self.mapping = new
        self.install_hooks()
        self.save()
        self._status("Taбlицa JDF пrиmenena")

    def reset(self):
        self.mapping=DEFAULT.copy(); self.put_map(); self.install_hooks(); self.save()

    def change_percent(self,v):
        self.percent=int(float(v)); self.pct.config(text=f"{self.percent}%")

    def remove_hooks(self):
        # Unhook every suppressed key immediately so normal typing is restored.
        for hook in self.hooks:
            try:
                keyboard.unhook(hook)
            except Exception:
                pass
        self.hooks = []

    def install_hooks(self):
        self.remove_hooks()
        if not self.enabled:
            return

        # keyboard hooks are registered by physical key names. Map Russian
        # letters to their physical positions on a standard ЙЦУКЕН keyboard.
        # This is important for letters such as Д (physical L key).
        ru_physical = {
            "й": "q", "ц": "w", "у": "e", "к": "r", "е": "t",
            "н": "y", "г": "u", "ш": "i", "щ": "o", "з": "p",
            "х": "[", "ъ": "]",
            "ф": "a", "ы": "s", "в": "d", "а": "f", "п": "g",
            "р": "h", "о": "j", "л": "k", "д": "l", "ж": ";",
            "э": "'", "я": "z", "ч": "x", "с": "c", "м": "v",
            "и": "b", "т": "n", "ь": "m", "б": ",", "ю": ".",
            "ё": "`"
        }

        for source in self.mapping:
            try:
                physical_key = ru_physical.get(source.lower(), source)
                hook = keyboard.on_press_key(
                    physical_key, self.handler(source), suppress=True
                )
                self.hooks.append(hook)
            except Exception:
                pass

    def handler(self, source):
        def cb(event):
            if self.injecting or event.event_type != "down" or not self.enabled:
                return

            # Read Windows' actual modifier state for consistent casing on all letters.
            try:
                user32 = ctypes.windll.user32
                shift_down = bool(user32.GetAsyncKeyState(0x10) & 0x8000)
                caps_on = bool(user32.GetKeyState(0x14) & 0x0001)
            except Exception:
                try:
                    shift_down = keyboard.is_pressed("shift")
                except Exception:
                    shift_down = False
                try:
                    caps_on = keyboard.is_toggled("caps lock")
                except Exception:
                    caps_on = False

            use_uppercase = bool(source.isalpha() and (shift_down ^ caps_on))
            replacement = self.mapping.get(source.lower(), source)
            if use_uppercase and replacement.isalpha():
                replacement = replacement.upper()

            self.injecting = True
            try:
                keyboard.write(replacement)
            finally:
                self.injecting = False
        return cb

    def toggle(self):
        # The hotkey callback runs on a keyboard listener thread; update Tk on its UI thread.
        try:
            self.root.after(0, self._toggle_main)
        except tk.TclError:
            pass

    def _toggle_main(self):
        self.enabled = not self.enabled
        self.install_hooks()
        self._status("Пreoбrazovanиe vklючeno" if self.enabled else "Пreoбrazovanиe vыklючeno")

    def _status(self,msg=None):
        self.toggle_btn.config(text="VЫKLЮЧИTЬ JDF" if self.enabled else "VКLЮЧИТЬ NАХ")
        self.page.itemconfigure(self.dot,fill="#ff1621" if self.enabled else "#858183")
        self.page.itemconfigure(self.state,text="VKLЮЧEN" if self.enabled else "VЫKLЮЧEN",
                                fill="#ff3841" if self.enabled else "#cccccc")
        self.status.set(msg or "")

    def close(self):
        self.enabled = False
        self.remove_hooks()
        try:
            keyboard.remove_hotkey(self.hotkey_handle)
        except Exception:
            pass
        self.root.destroy()

ICON = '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'
MARK = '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'

if __name__=="__main__":
    root=tk.Tk(); App(root); root.mainloop()
