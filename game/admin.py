from django.contrib import admin
from .models import (
    Technologie, Dogme, Gouvernement, CartePolitique,
    Batiment, TypeUnite, Terrain, Partie, Civilisation,
    RechercheTech, RechercheDogme, Ville, VilleBatiment,
    CitoyenAssigne, Unite, RouteCommerciale, CombatInfluence
)


# ==================== CONFIGURATION DU JEU ====================

@admin.register(Technologie)
class TechnologieAdmin(admin.ModelAdmin):
    list_display = ['nom', 'ere', 'cout_science', 'prerequis_1', 'prerequis_2', 'ordre_affichage']
    list_filter = ['ere']
    search_fields = ['nom', 'description']
    ordering = ['ordre_affichage', 'cout_science']


@admin.register(Dogme)
class DogmeAdmin(admin.ModelAdmin):
    list_display = ['nom', 'ere', 'cout_culture', 'prerequis_1', 'prerequis_2', 'ordre_affichage']
    list_filter = ['ere']
    search_fields = ['nom', 'description']
    ordering = ['ordre_affichage', 'cout_culture']


@admin.register(Gouvernement)
class GouvernementAdmin(admin.ModelAdmin):
    list_display = ['nom', 'dogme_prerequis', 'slots_militaire', 'slots_economique', 'slots_diplomatique', 'slots_merveille']
    search_fields = ['nom']


@admin.register(CartePolitique)
class CartePolitiqueAdmin(admin.ModelAdmin):
    list_display = ['nom', 'type_slot', 'dogme_prerequis', 'description']
    list_filter = ['type_slot']
    search_fields = ['nom', 'description']


@admin.register(Batiment)
class BatimentAdmin(admin.ModelAdmin):
    list_display = ['nom', 'type', 'cout_production', 'cout_or', 'tech_prerequis', 
                    'bonus_science', 'bonus_culture', 'bonus_or']
    list_filter = ['type', 'tech_prerequis']
    search_fields = ['nom', 'description']
    fieldsets = (
        ('Informations de base', {
            'fields': ('nom', 'type', 'description', 'tech_prerequis')
        }),
        ('Coûts', {
            'fields': ('cout_production', 'cout_or')
        }),
        ('Bonus par tour', {
            'fields': ('bonus_nourriture', 'bonus_production', 'bonus_or', 
                      'bonus_science', 'bonus_culture', 'bonus_influence', 'bonus_defense')
        }),
        ('Bonus en pourcentage (JSON)', {
            'fields': ('bonus_pourcentage_json',),
            'classes': ('collapse',)
        }),
    )


@admin.register(TypeUnite)
class TypeUniteAdmin(admin.ModelAdmin):
    list_display = ['nom', 'type', 'cout_production', 'force_attaque', 'force_defense', 
                    'points_mouvement', 'tech_prerequis']
    list_filter = ['type', 'tech_prerequis']
    search_fields = ['nom', 'description']
    fieldsets = (
        ('Informations de base', {
            'fields': ('nom', 'type', 'description', 'tech_prerequis', 'ressource_requise')
        }),
        ('Coûts', {
            'fields': ('cout_production', 'cout_or')
        }),
        ('Caractéristiques de combat', {
            'fields': ('force_attaque', 'force_defense', 'portee', 'points_vie_max')
        }),
        ('Mouvement', {
            'fields': ('points_mouvement',)
        }),
        ('Spécial', {
            'fields': ('charges', 'consomme_population', 'bonus_special_json'),
            'classes': ('collapse',)
        }),
    )


# ==================== TERRAIN ET CARTE ====================

@admin.register(Terrain)
class TerrainAdmin(admin.ModelAdmin):
    list_display = ['partie', 'coord_x', 'coord_y', 'type_terrain', 'ressource_type', 
                    'amelioration_type', 'ville_proprietaire']
    list_filter = ['partie', 'type_terrain', 'ressource_type', 'amelioration_type']
    search_fields = ['coord_x', 'coord_y']
    ordering = ['partie', 'coord_y', 'coord_x']


# ==================== PARTIE ET CIVILISATIONS ====================

@admin.register(Partie)
class PartieAdmin(admin.ModelAdmin):
    list_display = ['nom', 'tour_actuel', 'tour_max', 'taille_carte_x', 'taille_carte_y', 
                    'termine', 'gagnant', 'date_creation']
    list_filter = ['termine', 'date_creation']
    search_fields = ['nom']
    readonly_fields = ['date_creation']


@admin.register(Civilisation)
class CivilisationAdmin(admin.ModelAdmin):
    list_display = ['nom', 'nom_leader', 'partie', 'est_ia', 'est_elimine', 
                    'score_total', 'or_total', 'gouvernement_actuel']
    list_filter = ['partie', 'est_ia', 'est_elimine']
    search_fields = ['nom', 'nom_leader']
    fieldsets = (
        ('Informations de base', {
            'fields': ('partie', 'nom', 'nom_leader', 'couleur', 'est_ia', 'est_elimine')
        }),
        ('Ressources par tour', {
            'fields': ('or_par_tour', 'science_par_tour', 'culture_par_tour')
        }),
        ('Réserves', {
            'fields': ('or_total', 'science_accumulee', 'culture_accumulee')
        }),
        ('Gouvernement et politiques', {
            'fields': ('gouvernement_actuel', 'cartes_politiques_actives')
        }),
        ('Progression', {
            'fields': ('technologies_decouvertes', 'dogmes_decouverts', 'score_total')
        }),
    )
    filter_horizontal = ['technologies_decouvertes', 'dogmes_decouverts', 'cartes_politiques_actives']


@admin.register(RechercheTech)
class RechercheTechAdmin(admin.ModelAdmin):
    list_display = ['civilisation', 'technologie_cible', 'points_accumules', 'progression']
    search_fields = ['civilisation__nom', 'technologie_cible__nom']
    
    def progression(self, obj):
        return f"{obj.points_accumules}/{obj.technologie_cible.cout_science}"
    progression.short_description = 'Progression'


@admin.register(RechercheDogme)
class RechercheDogmeAdmin(admin.ModelAdmin):
    list_display = ['civilisation', 'dogme_cible', 'points_accumules', 'progression']
    search_fields = ['civilisation__nom', 'dogme_cible__nom']
    
    def progression(self, obj):
        return f"{obj.points_accumules}/{obj.dogme_cible.cout_culture}"
    progression.short_description = 'Progression'


# ==================== VILLES ====================

@admin.register(Ville)
class VilleAdmin(admin.ModelAdmin):
    list_display = ['nom', 'civilisation', 'coord_x', 'coord_y', 'population', 
                    'production_par_tour', 'science_par_tour', 'culture_par_tour']
    list_filter = ['civilisation', 'partie']
    search_fields = ['nom', 'civilisation__nom']
    fieldsets = (
        ('Informations de base', {
            'fields': ('civilisation', 'partie', 'nom', 'coord_x', 'coord_y', 'fondee_au_tour')
        }),
        ('Population et croissance', {
            'fields': ('population', 'nourriture_accumulee', 'nourriture_pour_croissance')
        }),
        ('Production', {
            'fields': ('production_accumulee', 'production_en_cours_type', 'production_en_cours_id')
        }),
        ('Défense', {
            'fields': ('points_defense', 'points_defense_actuels')
        }),
        ('Statistiques par tour (calculées)', {
            'fields': ('nourriture_par_tour', 'production_par_tour', 'or_par_tour', 
                      'science_par_tour', 'culture_par_tour', 'influence_par_tour'),
            'classes': ('collapse',)
        }),
    )


@admin.register(VilleBatiment)
class VilleBatimentAdmin(admin.ModelAdmin):
    list_display = ['ville', 'batiment', 'construit_au_tour']
    list_filter = ['ville__civilisation', 'batiment__type']
    search_fields = ['ville__nom', 'batiment__nom']


@admin.register(CitoyenAssigne)
class CitoyenAssigneAdmin(admin.ModelAdmin):
    list_display = ['ville', 'terrain', 'rendement']
    list_filter = ['ville__civilisation']
    search_fields = ['ville__nom']
    
    def rendement(self, obj):
        r = obj.terrain.rendement_total()
        return f"🍎{r['nourriture']} ⚙️{r['production']} 💰{r['or']}"
    rendement.short_description = 'Rendement'


# ==================== UNITÉS ====================

@admin.register(Unite)
class UniteAdmin(admin.ModelAdmin):
    list_display = ['get_nom', 'type_unite', 'civilisation', 'coord_x', 'coord_y', 
                    'points_vie_actuels', 'points_mouvement_restants', 'niveau']
    list_filter = ['civilisation', 'type_unite__type', 'partie']
    search_fields = ['nom_personnalise', 'type_unite__nom', 'civilisation__nom']
    
    def get_nom(self, obj):
        return obj.nom_personnalise if obj.nom_personnalise else obj.type_unite.nom
    get_nom.short_description = 'Nom'


# ==================== ROUTES COMMERCIALES ====================

@admin.register(RouteCommerciale)
class RouteCommercialeAdmin(admin.ModelAdmin):
    list_display = ['ville_origine', 'ville_destination', 'or_par_tour', 
                    'est_internationale', 'duree_restante', 'creee_au_tour']
    list_filter = ['est_internationale', 'partie']
    search_fields = ['ville_origine__nom', 'ville_destination__nom']


# ==================== COMBAT D'INFLUENCE ====================

@admin.register(CombatInfluence)
class CombatInfluenceAdmin(admin.ModelAdmin):
    list_display = ['ville_dominante', 'ville_cible', 'points_accumules', 'points_requis', 'progression']
    list_filter = ['partie']
    search_fields = ['ville_dominante__nom', 'ville_cible__nom']
    
    def progression(self, obj):
        pourcentage = (obj.points_accumules / obj.points_requis) * 100
        return f"{obj.points_accumules}/{obj.points_requis} ({pourcentage:.1f}%)"
    progression.short_description = 'Progression'