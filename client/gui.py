import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import time
import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext

# ============================================================
# THÈME LUXE : Noir, Blanc, Or
# ============================================================
COLORS = {
    'bg_dark': '#0a0a0a',
    'bg_card': '#141414',
    'bg_input': '#1e1e1e',
    'gold': '#D4AF37',
    'gold_light': '#F4D03F',
    'gold_dark': '#B8960C',
    'white': '#FFFFFF',
    'white_soft': '#B0B0B0',
    'border': '#2a2a2a',
}

FONTS = {
    'title': ('Helvetica', 26, 'bold'),
    'subtitle': ('Helvetica', 14, 'bold'),
    'heading': ('Helvetica', 13, 'bold'),
    'body': ('Helvetica', 11),
    'body_bold': ('Helvetica', 11, 'bold'),
    'small': ('Helvetica', 9),
    'mono': ('Courier', 10),
    'button': ('Helvetica', 11, 'bold'),
    'entry': ('Helvetica', 12),
}

class BankClientGUI:
    def __init__(self, network_client):
        self.client = network_client
        
        self.root = tk.Tk()
        self.root.title("BANKING SYSTEM")
        self.root.geometry("1050x720")
        self.root.resizable(False, False)
        self.root.minsize(1050, 720)
        self.root.maxsize(1050, 720)
        self.root.configure(bg=COLORS['bg_dark'])
        self.root.protocol("WM_DELETE_WINDOW", self.on_close)
        
        # Centrer
        self.root.update_idletasks()
        w, h = 1050, 720
        x = (self.root.winfo_screenwidth() // 2) - (w // 2)
        y = (self.root.winfo_screenheight() // 2) - (h // 2)
        self.root.geometry(f'{w}x{h}+{x}+{y}')
        
        self.current_role = None
        self.username_display = tk.StringVar(value="")
        
        self.login_frame = tk.Frame(self.root, bg=COLORS['bg_dark'])
        self.main_frame = tk.Frame(self.root, bg=COLORS['bg_dark'])
        
        self.admin_users_tab = None
        self.admin_audit_tab = None
        self.admin_stats_tab = None
        self.admin_deposit_tab = None
        self.employee_ops_tab = None
        self.employee_loans_tab = None
        
        self.create_login_screen()
        self.create_main_structure()
        self.show_login()
        
        self.client.add_message_callback(self.handle_incoming)
    
    # ============================================================
    # ÉCRAN DE CONNEXION - DESIGN LUXE
    # ============================================================
    def create_login_screen(self):
        # Fond plein écran
        bg_canvas = tk.Canvas(self.login_frame, bg=COLORS['bg_dark'], 
                             highlightthickness=0)
        bg_canvas.pack(fill=tk.BOTH, expand=True)
        
        # Dégradé subtil (lignes décoratives)
        for i in range(5):
            y = 50 + i * 130
            alpha = 0.03 * (i + 1)
            bg_canvas.create_line(0, y, 1050, y, fill=COLORS['gold'], width=1)
        
        # Carte centrale
        card_width, card_height = 440, 540
        x1 = (1050 - card_width) // 2
        y1 = (720 - card_height) // 2
        
        # Ombre de la carte
        bg_canvas.create_rectangle(x1+4, y1+4, x1+card_width+4, y1+card_height+4,
                                   fill='#000000', outline='', stipple='gray25')
        
        # Fond de la carte
        bg_canvas.create_rectangle(x1, y1, x1+card_width, y1+card_height,
                                   fill=COLORS['bg_card'], outline=COLORS['gold'],
                                   width=1)
        
        # Bande dorée en haut
        bg_canvas.create_rectangle(x1, y1, x1+card_width, y1+3, 
                                   fill=COLORS['gold'], outline='')
        
        # Icône / Logo
        bg_canvas.create_text(x1 + card_width//2, y1 + 55,
                             text="🏦", font=('Helvetica', 40))
        
        # Titre
        bg_canvas.create_text(x1 + card_width//2, y1 + 95,
                             text="BANKING", font=FONTS['title'], fill=COLORS['white'])
        bg_canvas.create_text(x1 + card_width//2, y1 + 125,
                             text="SYSTEM", font=FONTS['title'], fill=COLORS['gold'])
        
        # Ligne dorée sous le titre
        bg_canvas.create_line(x1 + 60, y1 + 145, x1 + card_width - 60, y1 + 145,
                             fill=COLORS['gold'], width=1)
        
        # Sous-titre
        bg_canvas.create_text(x1 + card_width//2, y1 + 170,
                             text="Plateforme Bancaire Professionnelle",
                             font=FONTS['small'], fill=COLORS['white_soft'])
        
        # --- CHAMPS DE SAISIE ---
        field_y = y1 + 210
        
        # Username
        bg_canvas.create_text(x1 + 70, field_y - 8,
                             text="IDENTIFIANT", font=('Helvetica', 8, 'bold'),
                             fill=COLORS['gold'], anchor='w')
        self._draw_input_bg(bg_canvas, x1+50, field_y, card_width-100, 40)
        self.username_entry = tk.Entry(self.login_frame, font=FONTS['entry'],
                                       bg=COLORS['bg_input'], fg=COLORS['white'],
                                       insertbackground=COLORS['gold'],
                                       relief=tk.FLAT, bd=0, width=30)
        self.username_entry.insert(0, "admin")
        bg_canvas.create_window(x1 + card_width//2, field_y + 20, 
                               window=self.username_entry, width=card_width-120)
        
        # Password
        field_y += 70
        bg_canvas.create_text(x1 + 70, field_y - 8,
                             text="MOT DE PASSE", font=('Helvetica', 8, 'bold'),
                             fill=COLORS['gold'], anchor='w')
        self._draw_input_bg(bg_canvas, x1+50, field_y, card_width-100, 40)
        self.password_entry = tk.Entry(self.login_frame, font=FONTS['entry'], show="*",
                                       bg=COLORS['bg_input'], fg=COLORS['white'],
                                       insertbackground=COLORS['gold'],
                                       relief=tk.FLAT, bd=0, width=30)
        self.password_entry.insert(0, "admin123456")
        bg_canvas.create_window(x1 + card_width//2, field_y + 20,
                               window=self.password_entry, width=card_width-120)
        
        # --- BOUTONS ---
        btn_y = y1 + 370
        
        # Bouton Connexion (Or)
        self._draw_button(bg_canvas, x1 + 70, btn_y, 130, 40,
                         "SE CONNECTER", COLORS['gold'], COLORS['bg_dark'],
                         self.login, 'login_btn')
        
        # Bouton Inscription (Noir bordure or)
        self._draw_button(bg_canvas, x1 + card_width - 200, btn_y, 130, 40,
                         "S'INSCRIRE", COLORS['bg_card'], COLORS['gold'],
                         self.show_register, 'register_btn',
                         outline=COLORS['gold'])
        
        # --- CONFIG SERVEUR ---
        cfg_y = y1 + 430
        bg_canvas.create_line(x1 + 40, cfg_y, x1 + card_width - 40, cfg_y,
                             fill=COLORS['border'], width=1)
        
        bg_canvas.create_text(x1 + card_width//2, cfg_y + 20,
                             text="⚙  CONFIGURATION SERVEUR",
                             font=('Helvetica', 9, 'bold'), fill=COLORS['gold'])
        
        # IP
        cfg_y += 45
        bg_canvas.create_text(x1 + 75, cfg_y - 8,
                             text="Adresse IP", font=('Helvetica', 8),
                             fill=COLORS['white_soft'], anchor='w')
        self._draw_input_bg(bg_canvas, x1+55, cfg_y, 150, 32)
        self.server_ip = tk.Entry(self.login_frame, font=('Helvetica', 10),
                                  bg=COLORS['bg_input'], fg=COLORS['white'],
                                  insertbackground=COLORS['gold'],
                                  relief=tk.FLAT, bd=0, width=16)
        self.server_ip.insert(0, "127.0.0.1")
        bg_canvas.create_window(x1 + 130, cfg_y + 16, window=self.server_ip)
        
        # Port
        bg_canvas.create_text(x1 + 275, cfg_y - 8,
                             text="Port", font=('Helvetica', 8),
                             fill=COLORS['white_soft'], anchor='w')
        self._draw_input_bg(bg_canvas, x1+255, cfg_y, 70, 32)
        self.server_port = tk.Entry(self.login_frame, font=('Helvetica', 10),
                                    bg=COLORS['bg_input'], fg=COLORS['white'],
                                    insertbackground=COLORS['gold'],
                                    relief=tk.FLAT, bd=0, width=6)
        self.server_port.insert(0, "5555")
        bg_canvas.create_window(x1 + 290, cfg_y + 16, window=self.server_port)
        
        # Bouton Découvrir
        cfg_y += 50
        self._draw_button(bg_canvas, x1 + card_width//2 - 80, cfg_y, 160, 32,
                         "🔍  DÉCOUVRIR LE SERVEUR", COLORS['bg_input'], COLORS['gold'],
                         self.discover, 'discover_btn',
                         outline=COLORS['border'], small=True)
        
        # Footer
        bg_canvas.create_text(x1 + card_width//2, y1 + card_height - 20,
                             text="admin / admin123456  •  v1.0",
                             font=('Helvetica', 7), fill=COLORS['border'])
        
        # Événements souris pour les boutons
        bg_canvas.tag_bind('login_btn', '<Enter>', 
                          lambda e: self._hover_btn(bg_canvas, 'login_btn', True))
        bg_canvas.tag_bind('login_btn', '<Leave>',
                          lambda e: self._hover_btn(bg_canvas, 'login_btn', False))
        bg_canvas.tag_bind('register_btn', '<Enter>',
                          lambda e: self._hover_btn(bg_canvas, 'register_btn', True, True))
        bg_canvas.tag_bind('register_btn', '<Leave>',
                          lambda e: self._hover_btn(bg_canvas, 'register_btn', False, True))
        bg_canvas.tag_bind('discover_btn', '<Enter>',
                          lambda e: self._hover_btn(bg_canvas, 'discover_btn', True, False, True))
        bg_canvas.tag_bind('discover_btn', '<Leave>',
                          lambda e: self._hover_btn(bg_canvas, 'discover_btn', False, False, True))
    
    def _draw_input_bg(self, canvas, x, y, w, h):
        """Fond de champ de saisie"""
        canvas.create_rectangle(x, y, x+w, y+h, 
                               fill=COLORS['bg_input'], outline=COLORS['border'],
                               width=1)
    
    def _draw_button(self, canvas, x, y, w, h, text, bg, fg, cmd, tag,
                    outline=None, small=False):
        """Dessine un bouton"""
        color = outline if outline else bg
        rect = canvas.create_rectangle(x, y, x+w, y+h,
                                       fill=bg, outline=color, width=1)
        txt = canvas.create_text(x + w//2, y + h//2, text=text,
                                fill=fg, font=FONTS['small'] if small else FONTS['button'])
        
        canvas.tag_bind(rect, '<Button-1>', lambda e: cmd())
        canvas.tag_bind(txt, '<Button-1>', lambda e: cmd())
        
        # Stocker les IDs pour le hover
        canvas.addtag_withtag(tag, rect)
        canvas.addtag_withtag(tag, txt)
    
    def _hover_btn(self, canvas, tag, enter, outline=False, small=False):
        """Effet hover"""
        color = COLORS['gold_light'] if enter else (COLORS['gold'] if not outline else COLORS['gold_dark'])
        for item in canvas.find_withtag(tag):
            if canvas.type(item) == 'rectangle':
                canvas.itemconfig(item, outline=color, width=2 if enter else 1)
    
    # ============================================================
    # STRUCTURE PRINCIPALE
    # ============================================================
    def create_main_structure(self):
        # Barre supérieure
        self.top_bar = tk.Frame(self.main_frame, bg=COLORS['bg_card'], height=50)
        self.top_bar.pack(fill=tk.X)
        self.top_bar.pack_propagate(False)
        
        tk.Label(self.top_bar, text="BANKING SYSTEM", font=('Helvetica', 14, 'bold'),
                fg=COLORS['gold'], bg=COLORS['bg_card']).pack(side=tk.LEFT, padx=20, pady=10)
        
        tk.Label(self.top_bar, textvariable=self.username_display,
                font=FONTS['body_bold'], fg=COLORS['white'],
                bg=COLORS['bg_card']).pack(side=tk.LEFT, padx=10)
        
        tk.Frame(self.main_frame, bg=COLORS['gold'], height=2).pack(fill=tk.X)
        
        # Notebook
        style = ttk.Style()
        style.theme_use('clam')
        style.configure('Luxe.TNotebook', background=COLORS['bg_dark'], borderwidth=0)
        style.configure('Luxe.TNotebook.Tab', background=COLORS['bg_card'],
                       foreground=COLORS['white_soft'], padding=[20, 10],
                       font=FONTS['body_bold'], borderwidth=0)
        style.map('Luxe.TNotebook.Tab', background=[('selected', COLORS['gold'])],
                 foreground=[('selected', COLORS['bg_dark'])])
        
        self.notebook = ttk.Notebook(self.main_frame, style='Luxe.TNotebook')
        self.notebook.pack(fill=tk.BOTH, expand=True, padx=2, pady=2)
        
        # Déconnexion
        logout_btn = tk.Button(self.top_bar, text="🚪 Déconnexion",
                              font=FONTS['small'], fg=COLORS['white_soft'],
                              bg=COLORS['bg_card'], bd=0, cursor='hand2',
                              activebackground=COLORS['bg_card'],
                              activeforeground=COLORS['gold'],
                              command=self.logout)
        logout_btn.pack(side=tk.RIGHT, padx=20)
        
        self._create_account_tab()
        self._create_transfer_tab()
        self._create_history_tab()
        self._create_chat_tab()
    
    def _create_luxe_frame(self, parent):
        return tk.Frame(parent, bg=COLORS['bg_dark'])
    
    def _create_card(self, parent, title=None):
        card = tk.Frame(parent, bg=COLORS['bg_card'],
                       highlightbackground=COLORS['border'], highlightthickness=1)
        if title:
            tk.Label(card, text=title, font=FONTS['heading'],
                    fg=COLORS['gold'], bg=COLORS['bg_card']).pack(pady=(15, 10))
            tk.Frame(card, bg=COLORS['gold'], height=1).pack(fill=tk.X, padx=20)
        return card
    
    def _create_entry(self, parent, show=None, width=30, pack_widget=True):
        entry = tk.Entry(parent, width=width, font=FONTS['entry'],
                        bg=COLORS['bg_input'], fg=COLORS['white'],
                        insertbackground=COLORS['gold'],
                        relief=tk.FLAT, bd=0, highlightthickness=1,
                        highlightbackground=COLORS['border'],
                        highlightcolor=COLORS['gold'])
        if show:
            entry.configure(show=show)
        if pack_widget:
            entry.pack(pady=2, ipady=6)
        return entry
    
    def _create_styled_button(self, parent, text, command, width=200):
        btn = tk.Button(parent, text=text, command=command,
                       font=FONTS['button'], fg=COLORS['bg_dark'],
                       bg=COLORS['gold'], bd=0, cursor='hand2',
                       activebackground=COLORS['gold_dark'],
                       activeforeground=COLORS['bg_dark'],
                       width=width//10, height=2)
        return btn
    
    def _create_styled_text(self, parent, height=10):
        return scrolledtext.ScrolledText(parent, height=height,
                                        bg=COLORS['bg_input'], fg=COLORS['white'],
                                        insertbackground=COLORS['gold'],
                                        font=FONTS['mono'],
                                        relief=tk.FLAT, bd=0,
                                        highlightthickness=1,
                                        highlightbackground=COLORS['border'])
    
    # ============================================================
    # ONGLETS
    # ============================================================
    def _create_account_tab(self):
        frame = self._create_luxe_frame(self.notebook)
        self.notebook.add(frame, text="  💰 MON COMPTE  ")
        
        tk.Label(frame, text="Mes Comptes Bancaires", font=FONTS['subtitle'],
                fg=COLORS['gold'], bg=COLORS['bg_dark']).pack(pady=20)
        
        card = self._create_card(frame)
        card.pack(fill=tk.X, padx=40, pady=10)
        
        self.accounts_text = self._create_styled_text(card, height=8)
        self.accounts_text.pack(fill=tk.X, padx=20, pady=15)
        
        self._create_styled_button(card, "🔄  ACTUALISER LE SOLDE",
                                   self.refresh_accounts).pack(pady=10)
    
    def _create_transfer_tab(self):
        frame = self._create_luxe_frame(self.notebook)
        self.notebook.add(frame, text="  💸 VIREMENT  ")
        
        tk.Label(frame, text="Effectuer un Virement", font=FONTS['subtitle'],
                fg=COLORS['gold'], bg=COLORS['bg_dark']).pack(pady=20)
        
        card = self._create_card(frame, "Détails du virement")
        card.pack(fill=tk.X, padx=40, pady=10)
        
        for label, attr in [("Compte destinataire", "transfer_account"),
                            ("Montant (FCFA)", "transfer_amount"),
                            ("Description", "transfer_desc")]:
            tk.Label(card, text=label, font=FONTS['body_bold'],
                    fg=COLORS['white_soft'], bg=COLORS['bg_card']).pack(pady=(10, 2))
            entry = self._create_entry(card, width=35)
            setattr(self, attr, entry)
        
        self._create_styled_button(card, "💸  EFFECTUER LE VIREMENT",
                                   self.do_transfer).pack(pady=20)
    
    def _create_history_tab(self):
        frame = self._create_luxe_frame(self.notebook)
        self.notebook.add(frame, text="  📊 HISTORIQUE  ")
        
        tk.Label(frame, text="Historique des Transactions", font=FONTS['subtitle'],
                fg=COLORS['gold'], bg=COLORS['bg_dark']).pack(pady=20)
        
        self.history_text = self._create_styled_text(frame, height=20)
        self.history_text.pack(fill=tk.BOTH, expand=True, padx=40, pady=10)
        
        self._create_styled_button(frame, "🔄  ACTUALISER",
                                   self.refresh_history).pack(pady=10)
    
    def _create_chat_tab(self):
        frame = self._create_luxe_frame(self.notebook)
        self.notebook.add(frame, text="  💬 MESSAGERIE  ")
        
        tk.Label(frame, text="Messagerie Interne", font=FONTS['subtitle'],
                fg=COLORS['gold'], bg=COLORS['bg_dark']).pack(pady=20)
        
        main = tk.Frame(frame, bg=COLORS['bg_dark'])
        main.pack(fill=tk.BOTH, expand=True, padx=40, pady=10)
        
        left = self._create_card(main, "En ligne")
        left.pack(side=tk.LEFT, fill=tk.Y, padx=(0, 10))
        
        self.online_users_listbox = tk.Listbox(left, width=22, height=15,
                                              bg=COLORS['bg_input'], fg=COLORS['white'],
                                              font=FONTS['body'],
                                              selectbackground=COLORS['gold'],
                                              selectforeground=COLORS['bg_dark'],
                                              relief=tk.FLAT, bd=0,
                                              highlightthickness=1,
                                              highlightbackground=COLORS['border'])
        self.online_users_listbox.pack(padx=15, pady=10)
        
        self._create_styled_button(left, "🔄  RAFRAÎCHIR",
                                   self.refresh_chat_users).pack(pady=5, padx=15)
        
        right = self._create_card(main, "Conversation")
        right.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)
        
        self.chat_display = self._create_styled_text(right, height=15)
        self.chat_display.pack(fill=tk.BOTH, expand=True, padx=15, pady=10)
        
        send_frame = tk.Frame(right, bg=COLORS['bg_card'])
        send_frame.pack(fill=tk.X, padx=15, pady=10)
        
        self.chat_msg_entry = tk.Entry(send_frame, font=FONTS['entry'],
                                      bg=COLORS['bg_input'], fg=COLORS['white'],
                                      insertbackground=COLORS['gold'],
                                      relief=tk.FLAT, bd=0, highlightthickness=1,
                                      highlightbackground=COLORS['border'],
                                      highlightcolor=COLORS['gold'])
        self.chat_msg_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 10), ipady=6)
        self.chat_msg_entry.bind('<Return>', lambda e: self.send_chat())
        
        self._create_styled_button(send_frame, "📨  ENVOYER",
                                   self.send_chat).pack(side=tk.RIGHT)
        
        self.root.after(2000, self.auto_refresh_chat)
    
    def _create_admin_tabs(self):
        if self.admin_users_tab:
            return
        
        # Utilisateurs
        self.admin_users_tab = self._create_luxe_frame(self.notebook)
        self.notebook.add(self.admin_users_tab, text="  👥 UTILISATEURS  ")
        
        tk.Label(self.admin_users_tab, text="Gestion des Utilisateurs",
                font=FONTS['subtitle'], fg=COLORS['gold'],
                bg=COLORS['bg_dark']).pack(pady=20)
        
        self.users_list = self._create_styled_text(self.admin_users_tab, height=15)
        self.users_list.pack(fill=tk.BOTH, expand=True, padx=40, pady=10)
        
        btn_frame = tk.Frame(self.admin_users_tab, bg=COLORS['bg_dark'])
        btn_frame.pack(pady=10)
        self._create_styled_button(btn_frame, "🔄  RAFRAÎCHIR",
                                   self.refresh_all_users).pack(side=tk.LEFT, padx=5)
        self._create_styled_button(btn_frame, "➕  CRÉER EMPLOYÉ",
                                   self.show_create_employee).pack(side=tk.LEFT, padx=5)
        
        # Audit
        self.admin_audit_tab = self._create_luxe_frame(self.notebook)
        self.notebook.add(self.admin_audit_tab, text="  📋 AUDIT  ")
        
        tk.Label(self.admin_audit_tab, text="Journaux d'Audit",
                font=FONTS['subtitle'], fg=COLORS['gold'],
                bg=COLORS['bg_dark']).pack(pady=20)
        
        self.audit_text = self._create_styled_text(self.admin_audit_tab, height=18)
        self.audit_text.pack(fill=tk.BOTH, expand=True, padx=40, pady=10)
        
        self._create_styled_button(self.admin_audit_tab, "🔄  RAFRAÎCHIR",
                                   self.refresh_audit).pack(pady=10)
        
        # Statistiques
        self.admin_stats_tab = self._create_luxe_frame(self.notebook)
        self.notebook.add(self.admin_stats_tab, text="  📈 STATISTIQUES  ")
        
        tk.Label(self.admin_stats_tab, text="Statistiques Bancaires",
                font=FONTS['subtitle'], fg=COLORS['gold'],
                bg=COLORS['bg_dark']).pack(pady=20)
        
        self.stats_text = tk.Text(self.admin_stats_tab, font=FONTS['body'],
                                  bg=COLORS['bg_input'], fg=COLORS['white'],
                                  relief=tk.FLAT, bd=0, highlightthickness=1,
                                  highlightbackground=COLORS['border'], height=12)
        self.stats_text.pack(fill=tk.BOTH, expand=True, padx=40, pady=10)
        
        self._create_styled_button(self.admin_stats_tab, "🔄  RAFRAÎCHIR",
                                   self.refresh_stats).pack(pady=10)
        
        # --- NOUVEL ONGLET : DÉPÔT ADMIN ---
        self.admin_deposit_tab = self._create_luxe_frame(self.notebook)
        self.notebook.add(self.admin_deposit_tab, text="  🏦 DÉPÔT ADMIN  ")
        
        tk.Label(self.admin_deposit_tab, text="Dépôt Administrateur", 
                font=FONTS['subtitle'], fg=COLORS['gold'], 
                bg=COLORS['bg_dark']).pack(pady=20)
        
        tk.Label(self.admin_deposit_tab, text="Créditer un compte sans condition de solde",
                font=FONTS['small'], fg=COLORS['white_soft'], 
                bg=COLORS['bg_dark']).pack(pady=(0, 10))
        
        # Carte informations
        card = self._create_card(self.admin_deposit_tab, "Crédit Administratif")
        card.pack(fill=tk.X, padx=40, pady=10)
        
        # Montant
        tk.Label(card, text="Montant à créditer (FCFA)", font=FONTS['body_bold'],
                fg=COLORS['white_soft'], bg=COLORS['bg_card']).pack(pady=(15, 2))
        
        amount_frame = tk.Frame(card, bg=COLORS['bg_card'])
        amount_frame.pack(pady=5)
        
        self.admin_deposit_amount = tk.Entry(amount_frame, font=FONTS['entry'], width=30,
                                            bg=COLORS['bg_input'], fg=COLORS['white'],
                                            insertbackground=COLORS['gold'],
                                            relief=tk.FLAT, bd=0, highlightthickness=1,
                                            highlightbackground=COLORS['border'],
                                            highlightcolor=COLORS['gold'])
        self.admin_deposit_amount.pack(side=tk.LEFT, ipady=6)
        
        # Boutons de montants rapides
        quick_frame = tk.Frame(card, bg=COLORS['bg_card'])
        quick_frame.pack(pady=5)
        
        for amount in [100000, 500000, 1000000, 5000000, 10000000, 50000000]:
            btn = tk.Button(quick_frame, text=f"{amount:,} FCFA".replace(',', ' '),
                          font=('Helvetica', 8), fg=COLORS['gold'], bg=COLORS['bg_input'],
                          bd=0, cursor='hand2', padx=8, pady=3,
                          activebackground=COLORS['gold'],
                          activeforeground=COLORS['bg_dark'],
                          command=lambda a=amount: self.admin_deposit_amount.insert(0, str(a)))
            btn.pack(side=tk.LEFT, padx=2)
        
        # Destinataire
        tk.Label(card, text="Nom d'utilisateur destinataire", font=FONTS['body_bold'],
                fg=COLORS['white_soft'], bg=COLORS['bg_card']).pack(pady=(15, 2))
        
        recipient_frame = tk.Frame(card, bg=COLORS['bg_card'])
        recipient_frame.pack(pady=5)
        
        self.admin_deposit_recipient = tk.Entry(recipient_frame, font=FONTS['entry'], width=25,
                                               bg=COLORS['bg_input'], fg=COLORS['white'],
                                               insertbackground=COLORS['gold'],
                                               relief=tk.FLAT, bd=0, highlightthickness=1,
                                               highlightbackground=COLORS['border'],
                                               highlightcolor=COLORS['gold'])
        self.admin_deposit_recipient.pack(side=tk.LEFT, padx=(0, 10), ipady=6)
        
        self._create_styled_button(recipient_frame, "🔍  VÉRIFIER", 
                                   self.verify_recipient).pack(side=tk.LEFT)
        
        # Info destinataire
        self.admin_recipient_info = tk.Label(card, text="", font=FONTS['small'],
                                            fg=COLORS['gold'], bg=COLORS['bg_card'])
        self.admin_recipient_info.pack(pady=5)
        
        # Description
        tk.Label(card, text="Motif du dépôt", font=FONTS['body_bold'],
                fg=COLORS['white_soft'], bg=COLORS['bg_card']).pack(pady=(15, 2))
        
        self.admin_deposit_desc = tk.Entry(card, font=FONTS['entry'], width=35,
                                          bg=COLORS['bg_input'], fg=COLORS['white'],
                                          insertbackground=COLORS['gold'],
                                          relief=tk.FLAT, bd=0, highlightthickness=1,
                                          highlightbackground=COLORS['border'],
                                          highlightcolor=COLORS['gold'])
        self.admin_deposit_desc.pack(pady=2, ipady=6)
        self.admin_deposit_desc.insert(0, "Dépôt administratif")
        
        # Bouton d'exécution
        tk.Frame(card, bg=COLORS['bg_card'], height=10).pack()
        
        self._create_styled_button(card, "💰  EFFECTUER LE DÉPÔT ADMINISTRATIF",
                                   self.admin_deposit_execute).pack(pady=20)
        
        # Zone de log
        self.admin_deposit_log = self._create_styled_text(self.admin_deposit_tab, height=8)
        self.admin_deposit_log.pack(fill=tk.BOTH, expand=True, padx=40, pady=10)
    
    def _create_employee_tabs(self):
        if self.employee_ops_tab:
            return
        
        self.employee_ops_tab = self._create_luxe_frame(self.notebook)
        self.notebook.add(self.employee_ops_tab, text="  🏧 OPÉRATIONS  ")
        
        tk.Label(self.employee_ops_tab, text="Opérations Bancaires",
                font=FONTS['subtitle'], fg=COLORS['gold'],
                bg=COLORS['bg_dark']).pack(pady=20)
        
        card = self._create_card(self.employee_ops_tab, "Dépôt / Retrait")
        card.pack(fill=tk.X, padx=40, pady=10)
        
        for label, attr in [("N° Compte client", "op_account"),
                            ("Montant (FCFA)", "op_amount"),
                            ("Description", "op_desc")]:
            tk.Label(card, text=label, font=FONTS['body_bold'],
                    fg=COLORS['white_soft'], bg=COLORS['bg_card']).pack(pady=(10, 2))
            entry = self._create_entry(card, width=35)
            setattr(self, attr, entry)
        
        btn_frame = tk.Frame(card, bg=COLORS['bg_card'])
        btn_frame.pack(pady=15)
        self._create_styled_button(btn_frame, "💰  DÉPÔT",
                                   lambda: self.do_operation('deposit')).pack(side=tk.LEFT, padx=5)
        self._create_styled_button(btn_frame, "💵  RETRAIT",
                                   lambda: self.do_operation('withdraw')).pack(side=tk.LEFT, padx=5)
        
        card2 = self._create_card(self.employee_ops_tab, "Recherche Client")
        card2.pack(fill=tk.X, padx=40, pady=10)
        
        tk.Label(card2, text="Nom d'utilisateur", font=FONTS['body_bold'],
                fg=COLORS['white_soft'], bg=COLORS['bg_card']).pack(pady=(10, 2))
        
        search_frame = tk.Frame(card2, bg=COLORS['bg_card'])
        search_frame.pack(pady=5)
        
        self.search_user_entry = self._create_entry(search_frame, width=25, pack_widget=False)
        self.search_user_entry.pack(side=tk.LEFT, padx=(0, 10), ipady=6)
        self._create_styled_button(search_frame, "🔍  RECHERCHER",
                                   self.search_user).pack(side=tk.LEFT)
        
        self.search_result = self._create_styled_text(card2, height=5)
        self.search_result.pack(fill=tk.X, padx=15, pady=10)
        
        self.employee_loans_tab = self._create_luxe_frame(self.notebook)
        self.notebook.add(self.employee_loans_tab, text="  🏠 PRÊTS  ")
        
        tk.Label(self.employee_loans_tab, text="Gestion des Prêts",
                font=FONTS['subtitle'], fg=COLORS['gold'],
                bg=COLORS['bg_dark']).pack(pady=20)
        
        card3 = self._create_card(self.employee_loans_tab, "Nouveau prêt")
        card3.pack(fill=tk.X, padx=40, pady=10)
        
        for label, attr, default in [("ID Client", "loan_user_id", ""),
                                      ("Montant (FCFA)", "loan_amount", ""),
                                      ("Durée (mois)", "loan_duration", "12"),
                                      ("Taux d'intérêt (%)", "loan_rate", "5.0")]:
            tk.Label(card3, text=label, font=FONTS['body_bold'],
                    fg=COLORS['white_soft'], bg=COLORS['bg_card']).pack(pady=(10, 2))
            entry = self._create_entry(card3, width=25)
            if default:
                entry.insert(0, default)
            setattr(self, attr, entry)
        
        self._create_styled_button(card3, "✅  CRÉER LE PRÊT",
                                   self.create_loan).pack(pady=20)
    
    # ============================================================
    # NAVIGATION
    # ============================================================
    def show_login(self):
        self.main_frame.pack_forget()
        self.login_frame.pack(fill=tk.BOTH, expand=True)
    
    def show_main(self):
        self.login_frame.pack_forget()
        self.main_frame.pack(fill=tk.BOTH, expand=True)
        self.username_display.set(f"👤 {self.client.username} · {self.current_role.upper()}")
        
        if self.current_role == 'admin':
            self._create_admin_tabs()
            self.refresh_all_users()
            self.refresh_audit()
            self.refresh_stats()
        if self.current_role in ['employee', 'admin']:
            self._create_employee_tabs()
        
        self.refresh_accounts()
        self.refresh_history()
        
        if self.current_role in ['admin', 'employee']:
            self.refresh_chat_users()
        else:
            try:
                for i in range(self.notebook.index('end')):
                    if 'MESSAGERIE' in self.notebook.tab(i, 'text'):
                        self.notebook.forget(i)
                        break
            except:
                pass
    
    # ============================================================
    # MÉTHODES MÉTIER (identiques)
    # ============================================================
    def connect_server(self):
        if not self.client.connected:
            ip = self.server_ip.get().strip()
            try:
                port = int(self.server_port.get().strip())
            except:
                return False
            return self.client.connect_to_server(ip, port)
        return True
    
    def login(self):
        username = self.username_entry.get().strip()
        password = self.password_entry.get().strip()
        
        if not username or not password:
            messagebox.showerror("Erreur", "Champs obligatoires")
            return
        
        if not self.connect_server():
            messagebox.showerror("Erreur", "Serveur non disponible")
            return
        
        response = self.client.authenticate(username, password)
        
        if response and response.get('success'):
            self.current_role = response.get('role', 'client')
            self.password_entry.delete(0, tk.END)
            self.show_main()
        else:
            msg = response.get('message', 'Échec') if response else 'Pas de réponse'
            messagebox.showerror("Erreur", msg)
    
    def show_register(self):
        try:
            dialog = tk.Toplevel(self.root)
            dialog.title("Inscription Client")
            dialog.geometry("380x350")
            dialog.configure(bg=COLORS['bg_card'])
            dialog.transient(self.root)
            
            tk.Label(dialog, text="Créer un Compte", font=FONTS['subtitle'],
                    fg=COLORS['gold'], bg=COLORS['bg_card']).pack(pady=20)
            
            entries = {}
            for label, key, is_pwd in [("Nom d'utilisateur", "reg_user", False),
                                        ("Mot de passe (min 8)", "reg_pwd", True),
                                        ("Confirmer le mot de passe", "reg_confirm", True)]:
                tk.Label(dialog, text=label, font=FONTS['small'],
                        fg=COLORS['white_soft'], bg=COLORS['bg_card']).pack(pady=(10, 2))
                e = tk.Entry(dialog, font=FONTS['entry'], width=30,
                           bg=COLORS['bg_input'], fg=COLORS['white'],
                           show="*" if is_pwd else "",
                           insertbackground=COLORS['gold'],
                           relief=tk.FLAT, bd=0, highlightthickness=1,
                           highlightbackground=COLORS['border'],
                           highlightcolor=COLORS['gold'])
                e.pack(pady=2, ipady=5)
                entries[key] = e
            
            def do_register():
                if entries['reg_pwd'].get() != entries['reg_confirm'].get():
                    messagebox.showerror("Erreur", "Mots de passe différents", parent=dialog)
                    return
                if not self.connect_server():
                    messagebox.showerror("Erreur", "Serveur non disponible", parent=dialog)
                    return
                msg = {'type': 'register', 'data': {
                    'username': entries['reg_user'].get().strip(),
                    'password': entries['reg_pwd'].get(), 'role': 'client'
                }}
                response = self.client.send_message(msg)
                if response and response.get('success'):
                    # Si le serveur retourne un token, l'utiliser pour auto-login
                    if response.get('session_token'):
                        self.client.session_token = response.get('session_token')
                        self.current_role = response.get('role', 'client')
                    messagebox.showinfo("Succès", response.get('message'), parent=dialog)
                    self.username_entry.delete(0, tk.END)
                    self.username_entry.insert(0, entries['reg_user'].get().strip())
                    self.password_entry.delete(0, tk.END)
                    self.password_entry.insert(0, entries['reg_pwd'].get())
                    dialog.destroy()
                else:
                    messagebox.showerror("Erreur", response.get('message', 'Échec'), parent=dialog)
            
            self._create_styled_button(dialog, "✅  S'INSCRIRE", do_register).pack(pady=20)
            
            # Préparer la fenêtre avant le grab_set()
            dialog.update_idletasks()
            dialog.grab_set()
        except Exception as e:
            messagebox.showerror("Erreur", f"Problème avec la fenêtre d'inscription:\n{str(e)}")
    
    def show_create_employee(self):
        try:
            dialog = tk.Toplevel(self.root)
            dialog.title("Créer un Employé")
            dialog.geometry("400x400")
            dialog.configure(bg=COLORS['bg_card'])
            dialog.transient(self.root)
            
            tk.Label(dialog, text="Nouvel Employé", font=FONTS['subtitle'],
                    fg=COLORS['gold'], bg=COLORS['bg_card']).pack(pady=20)
            
            entries = {}
            for field in ['username', 'password', 'full_name', 'email']:
                label = field.replace('_', ' ').title()
                tk.Label(dialog, text=label, font=FONTS['small'],
                        fg=COLORS['white_soft'], bg=COLORS['bg_card']).pack(pady=(10, 2))
                e = tk.Entry(dialog, font=FONTS['entry'], width=30,
                           bg=COLORS['bg_input'], fg=COLORS['white'],
                           show="*" if field == 'password' else "",
                           insertbackground=COLORS['gold'],
                           relief=tk.FLAT, bd=0, highlightthickness=1,
                           highlightbackground=COLORS['border'],
                           highlightcolor=COLORS['gold'])
                e.pack(pady=2, ipady=5)
                entries[field] = e
            
            def create():
                msg = {'type': 'register', 'data': {
                    'username': entries['username'].get().strip(),
                    'password': entries['password'].get(),
                    'role': 'employee',
                    'full_name': entries['full_name'].get().strip(),
                    'email': entries['email'].get().strip()
                }}
                response = self.client.send_message(msg)
                if response and response.get('success'):
                    messagebox.showinfo("Succès", response.get('message'), parent=dialog)
                    dialog.destroy()
                    self.refresh_all_users()
                else:
                    messagebox.showerror("Erreur", response.get('message', 'Échec'), parent=dialog)
            
            self._create_styled_button(dialog, "✅  CRÉER L'EMPLOYÉ", create).pack(pady=20)
            
            # Préparer la fenêtre avant le grab_set()
            dialog.update_idletasks()
            dialog.grab_set()
        except Exception as e:
            messagebox.showerror("Erreur", f"Problème avec la fenêtre de création:\n{str(e)}")
    
    def do_transfer(self):
        msg = {'type': 'transfer', 'data': {
            'to_account': self.transfer_account.get().strip(),
            'amount': float(self.transfer_amount.get().strip() or 0),
            'description': self.transfer_desc.get().strip()
        }}
        response = self.client.send_message(msg)
        if response and response.get('success'):
            messagebox.showinfo("✅ Succès", response.get('message'))
            self.refresh_accounts()
        else:
            messagebox.showerror("❌ Erreur", response.get('message', 'Échec'))
    
    def do_operation(self, op_type):
        msg = {'type': op_type, 'data': {
            'account_number': self.op_account.get().strip(),
            'amount': float(self.op_amount.get().strip() or 0),
            'description': self.op_desc.get().strip()
        }}
        response = self.client.send_message(msg)
        if response and response.get('success'):
            messagebox.showinfo("✅ Succès", response.get('message'))
        else:
            messagebox.showerror("❌ Erreur", response.get('message', 'Échec'))
    
    def search_user(self):
        username = self.search_user_entry.get().strip()
        response = self.client.send_message({'type': 'user_accounts', 'data': {'username': username}})
        self.search_result.delete(1.0, tk.END)
        if response and 'user' in response:
            u = response['user']
            self.search_result.insert(tk.END, f"👤 {u['username']} ({u['role']})\n")
            if 'accounts' in response:
                for a in response['accounts']:
                    self.search_result.insert(tk.END, f"💳 {a['account_number']}: {a['balance']:,.0f} FCFA\n")
    
    def create_loan(self):
        msg = {'type': 'loan_request', 'data': {
            'user_id': int(self.loan_user_id.get().strip() or 0),
            'amount': float(self.loan_amount.get().strip() or 0),
            'duration': int(self.loan_duration.get().strip() or 12),
            'interest_rate': float(self.loan_rate.get().strip() or 5)
        }}
        response = self.client.send_message(msg)
        if response and response.get('success'):
            messagebox.showinfo("✅ Succès", f"Prêt créé (ID: {response.get('loan_id')})")
        else:
            messagebox.showerror("❌ Erreur", response.get('message', 'Échec'))
    
    def refresh_accounts(self):
        response = self.client.send_message({'type': 'balance_query'})
        if self.accounts_text:
            self.accounts_text.delete(1.0, tk.END)
            if response and 'accounts' in response:
                total = 0
                for a in response['accounts']:
                    self.accounts_text.insert(tk.END,
                        f"💳 {a['account_number']}  │  {a['account_type']:10}  │  {a['balance']:>15,.0f} FCFA\n")
                    total += a['balance']
                self.accounts_text.insert(tk.END, f"\n{'─'*50}\n💰 SOLDE TOTAL : {total:,.0f} FCFA")
    
    def refresh_history(self):
        response = self.client.send_message({'type': 'transaction_history'})
        if self.history_text:
            self.history_text.delete(1.0, tk.END)
            if response and 'transactions' in response:
                for t in response['transactions']:
                    self.history_text.insert(tk.END,
                        f"[{str(t['timestamp'])[:19]}] {t['type']:10} │ {t['amount']:>12,.0f} FCFA\n")
    
    def refresh_chat_users(self):
        response = self.client.send_message({'type': 'online_users'})
        if self.online_users_listbox:
            self.online_users_listbox.delete(0, tk.END)
            if response and 'users' in response:
                for user in response['users']:
                    if user['username'] != self.client.username:
                        icon = '👑' if user['role'] == 'admin' else '🏦' if user['role'] == 'employee' else '👤'
                        self.online_users_listbox.insert(tk.END, f"  {icon} {user['username']}")
    
    def send_chat(self):
        if not self.chat_msg_entry:
            return
        message = self.chat_msg_entry.get().strip()
        if not message:
            return
        target = "all"
        if self.online_users_listbox:
            sel = self.online_users_listbox.curselection()
            if sel:
                parts = self.online_users_listbox.get(sel[0]).strip().split()
                if len(parts) >= 2:
                    target = parts[1]
        response = self.client.send_message({'type': 'chat_send', 'data': {'target': target, 'message': message}})
        if response and response.get('success'):
            if self.chat_display:
                self.chat_display.insert(tk.END, f"💬 Moi → {target}: {message}\n")
                self.chat_display.see(tk.END)
            self.chat_msg_entry.delete(0, tk.END)
    
    def auto_refresh_chat(self):
        try:
            response = self.client.send_message({'type': 'chat_get'})
            if response and 'messages' in response and self.chat_display:
                for msg in response['messages']:
                    self.chat_display.insert(tk.END, f"💬 {msg['from']}: {msg['message']}\n")
                    self.chat_display.see(tk.END)
        except:
            pass
        self.root.after(2000, self.auto_refresh_chat)
    
    def refresh_all_users(self):
        response = self.client.send_message({'type': 'all_users'})
        if hasattr(self, 'users_list') and self.users_list and response and 'users' in response:
            self.users_list.delete(1.0, tk.END)
            for u in response['users']:
                s = "🟢" if u['is_active'] else "🔴"
                self.users_list.insert(tk.END, f"{s} {u['username']:15} {u['role']:12} {u.get('full_name', 'N/A'):20}\n")
    
    def refresh_audit(self):
        response = self.client.send_message({'type': 'audit_logs'})
        if hasattr(self, 'audit_text') and self.audit_text and response and 'logs' in response:
            self.audit_text.delete(1.0, tk.END)
            for l in response['logs']:
                self.audit_text.insert(tk.END, f"[{str(l['timestamp'])[:19]}] {l.get('username', '?'):12} │ {l['action']}\n")
    
    def refresh_stats(self):
        response = self.client.send_message({'type': 'stats'})
        if hasattr(self, 'stats_text') and self.stats_text and response and 'stats' in response:
            s = response['stats']
            self.stats_text.delete(1.0, tk.END)
            self.stats_text.insert(tk.END, "╔══════════════════════════════════════╗\n")
            self.stats_text.insert(tk.END, "║       📊 STATISTIQUES BANCAIRES      ║\n")
            self.stats_text.insert(tk.END, "╠══════════════════════════════════════╣\n")
            self.stats_text.insert(tk.END, f"║  👥 Utilisateurs : {s['total_users']:<10}             ║\n")
            self.stats_text.insert(tk.END, f"║  💰 Solde total  : {s['total_balance']:>12,.0f} FCFA ║\n")
            self.stats_text.insert(tk.END, f"║  📈 Transactions : {s['total_transactions']:<10}             ║\n")
            self.stats_text.insert(tk.END, "╚══════════════════════════════════════╝\n")
    
    def discover(self):
        info = self.client.discover_server()
        if info:
            self.server_ip.delete(0, tk.END)
            self.server_ip.insert(0, info[0])
            self.server_port.delete(0, tk.END)
            self.server_port.insert(0, str(info[1]))
            messagebox.showinfo("✅ Serveur trouvé", f"{info[0]}:{info[1]}")
        else:
            messagebox.showwarning("⚠ Aucun serveur", "Vérifiez que le serveur est lancé")
    
    def logout(self):
        try:
            self.client.send_message({'type': 'logout'})
        except:
            pass
        self.client.disconnect()
        self.current_role = None
        for tab in [self.admin_users_tab, self.admin_audit_tab, self.admin_stats_tab,
                     self.employee_ops_tab, self.employee_loans_tab]:
            if tab:
                try:
                    self.notebook.forget(tab)
                except:
                    pass
        self.admin_users_tab = self.admin_audit_tab = self.admin_stats_tab = None
        self.employee_ops_tab = self.employee_loans_tab = None
        self.show_login()
    
    def handle_incoming(self, message):
        pass
    
    def on_close(self):
        try:
            self.client.send_message({'type': 'logout'})
        except:
            pass
        try:
            self.client.disconnect()
        except:
            pass
        self.root.destroy()
    
    def verify_recipient(self):
        """Vérifie le destinataire avant dépôt"""
        username = self.admin_deposit_recipient.get().strip()
        if not username:
            self.admin_recipient_info.config(text="⚠ Entrez un nom d'utilisateur", fg='#E74C3C')
            return
        
        response = self.client.send_message({'type': 'user_accounts', 'data': {'username': username}})
        if response and 'user' in response:
            u = response['user']
            active = "🟢 Actif" if u['is_active'] else "🔴 Inactif"
            self.admin_recipient_info.config(
                text=f"✅ {u['username']} ({u['role']}) - {active} | {u.get('full_name', 'N/A')}",
                fg='#27AE60')
            self._verified_recipient = username
        else:
            self.admin_recipient_info.config(text=f"❌ Utilisateur '{username}' non trouvé", fg='#E74C3C')
            self._verified_recipient = None
    
    def admin_deposit_execute(self):
        """Exécute le dépôt administratif"""
        username = self.admin_deposit_recipient.get().strip()
        amount_str = self.admin_deposit_amount.get().strip()
        description = self.admin_deposit_desc.get().strip()
        
        # Validation
        if not username:
            messagebox.showerror("Erreur", "Veuillez entrer un destinataire")
            return
        
        try:
            amount = float(amount_str)
        except ValueError:
            messagebox.showerror("Erreur", "Montant invalide")
            return
        
        if amount <= 0:
            messagebox.showerror("Erreur", "Le montant doit être positif")
            return
        
        if amount > 1000000000:
            if not messagebox.askyesno("Attention", f"Vous allez créditer {amount:,.0f} FCFA. Continuer ?"):
                return
        
        # Récupérer le compte du destinataire
        response = self.client.send_message({'type': 'user_accounts', 'data': {'username': username}})
        if not response or 'user' not in response or 'accounts' not in response:
            messagebox.showerror("Erreur", f"Utilisateur '{username}' non trouvé")
            return
        
        account_number = response['accounts'][0]['account_number']
        
        # Effectuer le dépôt
        deposit_msg = {
            'type': 'deposit',
            'data': {
                'account_number': account_number,
                'amount': amount,
                'description': description or 'Dépôt administratif'
            }
        }
        
        result = self.client.send_message(deposit_msg)
        
        if result and result.get('success'):
            # Log dans l'interface
            timestamp = time.strftime('%Y-%m-%d %H:%M:%S')
            self.admin_deposit_log.insert(tk.END, 
                f"[{timestamp}] ✅ {amount:,.0f} FCFA → {username} | {description}\n")
            self.admin_deposit_log.see(tk.END)
            
            messagebox.showinfo("✅ Succès", 
                f"Dépôt de {amount:,.0f} FCFA effectué sur le compte de {username}")
            
            # Vider les champs
            self.admin_deposit_amount.delete(0, tk.END)
            self.admin_recipient_info.config(text="")
            self._verified_recipient = None
            
            # Rafraîchir
            self.refresh_accounts()
            self.refresh_stats()
        else:
            msg = result.get('message', 'Échec du dépôt') if result else 'Pas de réponse'
            messagebox.showerror("❌ Erreur", msg)
            self.admin_deposit_log.insert(tk.END, 
                f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] ❌ Échec: {amount:,.0f} FCFA → {username} | {msg}\n")
            self.admin_deposit_log.see(tk.END)
    
    def run(self):
        self.root.mainloop()
