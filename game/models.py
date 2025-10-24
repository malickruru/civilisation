from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator
import json


# ==================== CONFIGURATION DU JEU ====================

class Technologie(models.Model):
    """Arbre technologique - Antiquité uniquement"""
    nom = models.CharField(max_length=100, unique=True)
    ere = models.CharField(max_length=50, default="ANTIQUE")
    cout_science = models.IntegerField(validators=[MinValueValidator(0)])
    
    # Prérequis (peut avoir 0, 1 ou 2 prérequis)
    prerequis_1 = models.ForeignKey('self', on_delete=models.SET_NULL, null=True, blank=True, related_name='tech_debloques_1')
    prerequis_2 = models.ForeignKey('self', on_delete=models.SET_NULL, null=True, blank=True, related_name='tech_debloques_2')
    
    ordre_affichage = models.IntegerField(default=0)
    description = models.TextField(blank=True)
    
    class Meta:
        verbose_name_plural = "Technologies"
        ordering = ['ordre_affichage', 'cout_science']
    
    def __str__(self):
        return self.nom


class Dogme(models.Model):
    """Arbre des dogmes/civics - Antiquité uniquement"""
    nom = models.CharField(max_length=100, unique=True)
    ere = models.CharField(max_length=50, default="ANTIQUE")
    cout_culture = models.IntegerField(validators=[MinValueValidator(0)])
    
    # Prérequis (peut avoir 0, 1 ou 2 prérequis)
    prerequis_1 = models.ForeignKey('self', on_delete=models.SET_NULL, null=True, blank=True, related_name='dogmes_debloques_1')
    prerequis_2 = models.ForeignKey('self', on_delete=models.SET_NULL, null=True, blank=True, related_name='dogmes_debloques_2')
    
    ordre_affichage = models.IntegerField(default=0)
    description = models.TextField(blank=True)
    
    class Meta:
        verbose_name_plural = "Dogmes"
        ordering = ['ordre_affichage', 'cout_culture']
    
    def __str__(self):
        return self.nom


class Gouvernement(models.Model):
    """Types de gouvernements disponibles"""
    nom = models.CharField(max_length=100, unique=True)
    dogme_prerequis = models.ForeignKey(Dogme, on_delete=models.CASCADE, related_name='gouvernements')
    
    slots_militaire = models.IntegerField(default=1, validators=[MinValueValidator(0)])
    slots_economique = models.IntegerField(default=1, validators=[MinValueValidator(0)])
    slots_diplomatique = models.IntegerField(default=1, validators=[MinValueValidator(0)])
    slots_merveille = models.IntegerField(default=0, validators=[MinValueValidator(0)])
    
    bonus_description = models.TextField(blank=True)
    
    def __str__(self):
        return self.nom


class CartePolitique(models.Model):
    """Cartes de politique débloquées par les dogmes"""
    TYPE_SLOT_CHOICES = [
        ('MILITAIRE', 'Militaire'),
        ('ECONOMIQUE', 'Économique'),
        ('DIPLOMATIQUE', 'Diplomatique'),
        ('MERVEILLE', 'Merveille'),
    ]
    
    nom = models.CharField(max_length=100, unique=True)
    type_slot = models.CharField(max_length=20, choices=TYPE_SLOT_CHOICES)
    dogme_prerequis = models.ForeignKey(Dogme, on_delete=models.CASCADE, related_name='cartes_politiques')
    
    # Bonus (stocké en JSON pour flexibilité)
    # Exemple: {"force_combat": 5, "production_colons": 15}
    bonus_json = models.TextField(default='{}')
    description = models.TextField()
    
    def __str__(self):
        return f"{self.nom} ({self.type_slot})"
    
    def get_bonus(self):
        return json.loads(self.bonus_json)
    
    def set_bonus(self, bonus_dict):
        self.bonus_json = json.dumps(bonus_dict)


class Batiment(models.Model):
    """Bâtiments constructibles dans les villes"""
    TYPE_CHOICES = [
        ('SCIENTIFIQUE', 'Scientifique'),
        ('CULTUREL', 'Culturel'),
        ('ECONOMIQUE', 'Économique'),
        ('LOISIR', 'Loisir'),
        ('MILITAIRE', 'Militaire'),
        ('DEFENSIF', 'Défensif'),
        ('PRODUCTION', 'Production'),
    ]
    
    nom = models.CharField(max_length=100, unique=True)
    type = models.CharField(max_length=20, choices=TYPE_CHOICES)
    
    cout_production = models.IntegerField(validators=[MinValueValidator(0)])
    cout_or = models.IntegerField(validators=[MinValueValidator(0)])
    
    # Bonus par tour
    bonus_nourriture = models.IntegerField(default=0)
    bonus_production = models.IntegerField(default=0)
    bonus_or = models.IntegerField(default=0)
    bonus_science = models.IntegerField(default=0)
    bonus_culture = models.IntegerField(default=0)
    bonus_influence = models.IntegerField(default=0)
    bonus_defense = models.IntegerField(default=0)
    
    # Bonus en pourcentage (stocké en JSON)
    # Exemple: {"croissance": 15, "production_militaire": 25}
    bonus_pourcentage_json = models.TextField(default='{}')
    
    tech_prerequis = models.ForeignKey(Technologie, on_delete=models.SET_NULL, null=True, blank=True, related_name='batiments')
    
    description = models.TextField(blank=True)
    
    def __str__(self):
        return self.nom
    
    def get_bonus_pourcentage(self):
        return json.loads(self.bonus_pourcentage_json)


class TypeUnite(models.Model):
    """Types d'unités (template)"""
    TYPE_CHOICES = [
        ('CORPS_A_CORPS', 'Corps à corps'),
        ('A_DISTANCE', 'À distance'),
        ('CAVALERIE', 'Cavalerie'),
        ('ANTI_CAVALERIE', 'Anti-cavalerie'),
        ('SIEGE', 'Siège'),
        ('NAVAL', 'Naval'),
        ('RECONNAISSANCE', 'Reconnaissance'),
        ('COLON', 'Colon'),
        ('CARAVANE', 'Caravane'),
        ('BATISSEUR', 'Bâtisseur'),
    ]
    
    nom = models.CharField(max_length=100, unique=True)
    type = models.CharField(max_length=20, choices=TYPE_CHOICES)
    
    cout_production = models.IntegerField(validators=[MinValueValidator(0)])
    cout_or = models.IntegerField(validators=[MinValueValidator(0)])
    
    force_attaque = models.IntegerField(default=0, validators=[MinValueValidator(0)])
    force_defense = models.IntegerField(default=0, validators=[MinValueValidator(0)])
    points_mouvement = models.IntegerField(default=2, validators=[MinValueValidator(1)])
    portee = models.IntegerField(default=0, validators=[MinValueValidator(0)])  # 0 = corps à corps
    points_vie_max = models.IntegerField(default=100, validators=[MinValueValidator(1)])
    
    # Ressource stratégique nécessaire (fer, chevaux, etc.)
    ressource_requise = models.CharField(max_length=50, blank=True, null=True)
    
    tech_prerequis = models.ForeignKey(Technologie, on_delete=models.SET_NULL, null=True, blank=True, related_name='unites')
    
    # Bonus spéciaux (JSON)
    # Exemple: {"bonus_vs_cavalerie": 10, "bonus_vs_ville": 20}
    bonus_special_json = models.TextField(default='{}')
    
    # Pour unités spéciales
    charges = models.IntegerField(default=0)  # Pour Bâtisseur (3 charges)
    consomme_population = models.BooleanField(default=False)  # Pour Colon
    
    description = models.TextField(blank=True)
    
    def __str__(self):
        return self.nom
    
    def get_bonus_special(self):
        return json.loads(self.bonus_special_json)


# ==================== TERRAIN ET CARTE ====================

class Terrain(models.Model):
    """Case de terrain sur la carte"""
    TYPE_TERRAIN_CHOICES = [
        ('PLAINE', 'Plaine'),
        ('PRAIRIE', 'Prairie'),
        ('COLLINE', 'Colline'),
        ('MONTAGNE', 'Montagne'),
        ('DESERT', 'Désert'),
        ('FORET', 'Forêt'),
        ('JUNGLE', 'Jungle'),
        ('COTE', 'Côte'),
        ('OCEAN', 'Océan'),
    ]
    
    RESSOURCE_CHOICES = [
        ('BLE', 'Blé'),
        ('BETAIL', 'Bétail'),
        ('POISSON', 'Poisson'),
        ('PIERRE', 'Pierre'),
        ('FER', 'Fer'),
        ('CHEVAUX', 'Chevaux'),
        ('SEL', 'Sel'),
        ('ARGENT', 'Argent'),
        ('MARBRE', 'Marbre'),
        ('SOIE', 'Soie'),
    ]
    
    AMELIORATION_CHOICES = [
        ('FERME', 'Ferme'),
        ('MINE', 'Mine'),
        ('CAMP', 'Camp'),
        ('CARRIERE', 'Carrière'),
        ('PLANTATION', 'Plantation'),
        ('ROUTE', 'Route'),
    ]
    
    partie = models.ForeignKey('Partie', on_delete=models.CASCADE, related_name='terrains')
    
    coord_x = models.IntegerField()
    coord_y = models.IntegerField()
    
    type_terrain = models.CharField(max_length=20, choices=TYPE_TERRAIN_CHOICES)
    
    # Rendements de base
    nourriture_base = models.IntegerField(default=0)
    production_base = models.IntegerField(default=0)
    or_base = models.IntegerField(default=0)
    
    # Ressource présente
    ressource_type = models.CharField(max_length=20, choices=RESSOURCE_CHOICES, blank=True, null=True)
    
    # Amélioration construite
    amelioration_type = models.CharField(max_length=20, choices=AMELIORATION_CHOICES, blank=True, null=True)
    
    # Propriété
    ville_proprietaire = models.ForeignKey('Ville', on_delete=models.SET_NULL, null=True, blank=True, related_name='cases_territoire')
    
    # Bonus
    riviere_adjacente = models.BooleanField(default=False)
    
    class Meta:
        unique_together = ['partie', 'coord_x', 'coord_y']
        ordering = ['coord_y', 'coord_x']
    
    def __str__(self):
        return f"{self.type_terrain} ({self.coord_x}, {self.coord_y})"
    
    def rendement_total(self):
        """Calcule le rendement total (base + ressource + amélioration)"""
        nourriture = self.nourriture_base
        production = self.production_base
        or_ = self.or_base
        
        # Bonus rivière
        if self.riviere_adjacente:
            nourriture += 1
            or_ += 1
        
        # Bonus ressource
        if self.ressource_type in ['BLE', 'BETAIL', 'POISSON']:
            nourriture += 1
        elif self.ressource_type == 'PIERRE':
            production += 1
        elif self.ressource_type in ['SEL', 'ARGENT', 'MARBRE', 'SOIE']:
            or_ += 4
        
        # Bonus amélioration
        if self.amelioration_type == 'FERME':
            nourriture += 1
        elif self.amelioration_type == 'MINE':
            production += 2
        elif self.amelioration_type == 'CAMP':
            nourriture += 1
            production += 1
        elif self.amelioration_type == 'CARRIERE':
            production += 1
        
        return {'nourriture': nourriture, 'production': production, 'or': or_}


# ==================== PARTIE ET CIVILISATIONS ====================

class Partie(models.Model):
    """Une partie en cours"""
    nom = models.CharField(max_length=200)
    date_creation = models.DateTimeField(auto_now_add=True)
    
    tour_actuel = models.IntegerField(default=1)
    tour_max = models.IntegerField(default=250)
    
    taille_carte_x = models.IntegerField(default=50)
    taille_carte_y = models.IntegerField(default=50)
    
    termine = models.BooleanField(default=False)
    gagnant = models.ForeignKey('Civilisation', on_delete=models.SET_NULL, null=True, blank=True, related_name='parties_gagnees')
    
    def __str__(self):
        return f"{self.nom} - Tour {self.tour_actuel}/{self.tour_max}"


class Civilisation(models.Model):
    """Civilisation jouée par un joueur ou IA"""
    partie = models.ForeignKey(Partie, on_delete=models.CASCADE, related_name='civilisations')
    
    nom = models.CharField(max_length=100)
    nom_leader = models.CharField(max_length=100)
    couleur = models.CharField(max_length=7, default='#FF0000')  # Code couleur hex
    
    est_ia = models.BooleanField(default=False)
    est_elimine = models.BooleanField(default=False)
    
    # Ressources par tour
    or_par_tour = models.IntegerField(default=0)
    science_par_tour = models.IntegerField(default=0)
    culture_par_tour = models.IntegerField(default=0)
    
    # Réserves
    or_total = models.IntegerField(default=0)
    science_accumulee = models.IntegerField(default=0)
    culture_accumulee = models.IntegerField(default=0)
    
    # Score
    score_total = models.IntegerField(default=0)
    
    # Gouvernement actuel
    gouvernement_actuel = models.ForeignKey(Gouvernement, on_delete=models.SET_NULL, null=True, blank=True, related_name='civilisations')
    
    # Technologies et dogmes découverts (many-to-many)
    technologies_decouvertes = models.ManyToManyField(Technologie, blank=True, related_name='civilisations_possedant')
    dogmes_decouverts = models.ManyToManyField(Dogme, blank=True, related_name='civilisations_possedant')
    
    # Cartes politiques actives
    cartes_politiques_actives = models.ManyToManyField(CartePolitique, blank=True, related_name='civilisations_utilisant')
    
    class Meta:
        unique_together = ['partie', 'nom']
    
    def __str__(self):
        return f"{self.nom} ({self.nom_leader})"


class RechercheTech(models.Model):
    """Recherche technologique en cours"""
    civilisation = models.OneToOneField(Civilisation, on_delete=models.CASCADE, related_name='recherche_tech_en_cours')
    technologie_cible = models.ForeignKey(Technologie, on_delete=models.CASCADE)
    points_accumules = models.IntegerField(default=0)
    
    def __str__(self):
        return f"{self.civilisation.nom} -> {self.technologie_cible.nom} ({self.points_accumules}/{self.technologie_cible.cout_science})"


class RechercheDogme(models.Model):
    """Recherche de dogme en cours"""
    civilisation = models.OneToOneField(Civilisation, on_delete=models.CASCADE, related_name='recherche_dogme_en_cours')
    dogme_cible = models.ForeignKey(Dogme, on_delete=models.CASCADE)
    points_accumules = models.IntegerField(default=0)
    
    def __str__(self):
        return f"{self.civilisation.nom} -> {self.dogme_cible.nom} ({self.points_accumules}/{self.dogme_cible.cout_culture})"


# ==================== VILLES ====================

class Ville(models.Model):
    """Ville appartenant à une civilisation"""
    civilisation = models.ForeignKey(Civilisation, on_delete=models.CASCADE, related_name='villes')
    partie = models.ForeignKey(Partie, on_delete=models.CASCADE, related_name='villes')
    
    nom = models.CharField(max_length=100)
    
    # Position (centre de la ville)
    coord_x = models.IntegerField()
    coord_y = models.IntegerField()
    
    # Population
    population = models.IntegerField(default=1, validators=[MinValueValidator(1)])
    nourriture_accumulee = models.IntegerField(default=0)
    nourriture_pour_croissance = models.IntegerField(default=100)
    
    # Production
    production_accumulee = models.IntegerField(default=0)
    
    # Production en cours
    production_en_cours_type = models.CharField(max_length=20, blank=True)  # 'BATIMENT', 'UNITE', 'MERVEILLE'
    production_en_cours_id = models.IntegerField(null=True, blank=True)
    
    # Défense
    points_defense = models.IntegerField(default=10)
    points_defense_actuels = models.IntegerField(default=10)
    
    # Statistiques par tour (calculées)
    nourriture_par_tour = models.IntegerField(default=0)
    production_par_tour = models.IntegerField(default=0)
    or_par_tour = models.IntegerField(default=0)
    science_par_tour = models.IntegerField(default=0)
    culture_par_tour = models.IntegerField(default=0)
    influence_par_tour = models.IntegerField(default=0)
    
    fondee_au_tour = models.IntegerField(default=1)
    
    class Meta:
        unique_together = ['partie', 'coord_x', 'coord_y']
        verbose_name_plural = "Villes"
    
    def __str__(self):
        return f"{self.nom} ({self.civilisation.nom})"


class VilleBatiment(models.Model):
    """Bâtiments construits dans une ville"""
    ville = models.ForeignKey(Ville, on_delete=models.CASCADE, related_name='batiments_construits')
    batiment = models.ForeignKey(Batiment, on_delete=models.CASCADE)
    
    construit_au_tour = models.IntegerField(default=1)
    
    class Meta:
        unique_together = ['ville', 'batiment']
    
    def __str__(self):
        return f"{self.batiment.nom} à {self.ville.nom}"


class CitoyenAssigne(models.Model):
    """Assignation d'un citoyen à une case de terrain"""
    ville = models.ForeignKey(Ville, on_delete=models.CASCADE, related_name='citoyens_assignes')
    terrain = models.ForeignKey(Terrain, on_delete=models.CASCADE, related_name='citoyen_travaillant')
    
    class Meta:
        unique_together = ['ville', 'terrain']
    
    def __str__(self):
        return f"Citoyen de {self.ville.nom} sur {self.terrain}"


# ==================== UNITÉS ====================

class Unite(models.Model):
    """Unité d'une civilisation sur la carte"""
    civilisation = models.ForeignKey(Civilisation, on_delete=models.CASCADE, related_name='unites')
    partie = models.ForeignKey(Partie, on_delete=models.CASCADE, related_name='unites')
    type_unite = models.ForeignKey(TypeUnite, on_delete=models.CASCADE)
    
    nom_personnalise = models.CharField(max_length=100, blank=True)
    
    # Position
    coord_x = models.IntegerField()
    coord_y = models.IntegerField()
    
    # État
    points_vie_actuels = models.IntegerField()
    points_mouvement_restants = models.IntegerField()
    
    # Pour unités spéciales
    charges_restantes = models.IntegerField(default=0)  # Bâtisseur
    
    a_deja_attaque = models.BooleanField(default=False)
    fortifiee = models.BooleanField(default=False)
    
    experience = models.IntegerField(default=0)
    niveau = models.IntegerField(default=1)
    
    creee_au_tour = models.IntegerField(default=1)
    
    def __str__(self):
        nom = self.nom_personnalise if self.nom_personnalise else self.type_unite.nom
        return f"{nom} ({self.civilisation.nom}) à ({self.coord_x}, {self.coord_y})"
    
    def save(self, *args, **kwargs):
        if not self.pk:  # Nouvelle unité
            self.points_vie_actuels = self.type_unite.points_vie_max
            self.points_mouvement_restants = self.type_unite.points_mouvement
            self.charges_restantes = self.type_unite.charges
        super().save(*args, **kwargs)


# ==================== ROUTES COMMERCIALES ====================

class RouteCommerciale(models.Model):
    """Route commerciale entre deux villes"""
    partie = models.ForeignKey(Partie, on_delete=models.CASCADE, related_name='routes_commerciales')
    caravane = models.OneToOneField(Unite, on_delete=models.CASCADE, related_name='route_commerciale')
    
    ville_origine = models.ForeignKey(Ville, on_delete=models.CASCADE, related_name='routes_origine')
    ville_destination = models.ForeignKey(Ville, on_delete=models.CASCADE, related_name='routes_destination')
    
    or_par_tour = models.IntegerField(default=1)
    
    creee_au_tour = models.IntegerField(default=1)
    duree_restante = models.IntegerField(default=250)  # 250 tours
    
    est_internationale = models.BooleanField(default=False)  # Entre deux civs différentes
    
    def __str__(self):
        return f"Route: {self.ville_origine.nom} -> {self.ville_destination.nom}"


# ==================== COMBAT D'INFLUENCE ====================

class CombatInfluence(models.Model):
    """Combat d'influence entre deux villes"""
    partie = models.ForeignKey(Partie, on_delete=models.CASCADE, related_name='combats_influence')
    
    ville_dominante = models.ForeignKey(Ville, on_delete=models.CASCADE, related_name='combats_influence_comme_dominante')
    ville_cible = models.ForeignKey(Ville, on_delete=models.CASCADE, related_name='combats_influence_comme_cible')
    
    points_accumules = models.IntegerField(default=0)
    points_requis = models.IntegerField(default=500)
    
    class Meta:
        unique_together = ['ville_dominante', 'ville_cible']
    
    def __str__(self):
        return f"{self.ville_dominante.nom} vs {self.ville_cible.nom}: {self.points_accumules}/{self.points_requis}"
