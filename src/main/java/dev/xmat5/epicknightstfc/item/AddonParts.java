package dev.xmat5.epicknightstfc.item;

import com.magistuarmory.api.item.ModItemsProvider;
import dev.architectury.registry.registries.RegistrySupplier;
import dev.xmat5.epicknightstfc.EpicKnightsTFC;
import net.minecraft.world.item.Item;

import java.util.ArrayList;
import java.util.List;

public class AddonParts extends ModItemsProvider {
    public static final AddonParts INSTANCE = new AddonParts();
    public static final List<RegistrySupplier<Item>> listWeaponParts = new ArrayList<>();
    public static final List<RegistrySupplier<Item>> listArmorParts = new ArrayList<>();

    private static final String[] WEAPON_PARTS = {
            "steel_arming_sword_type_xiii_blade",
            "steel_arming_sword_type_xiv_blade",
            "steel_arming_sword_type_xv_blade",
            "steel_bar_mace_head",
            "steel_battleaxe_blade",
            "steel_billhook_head",
            "steel_boar_spear_head",
            "steel_bollock_dagger_blade",
            "steel_broadaxe_blade",
            "steel_cavalry_sabre_blade",
            "steel_crow_beak_head",
            "steel_cutlass_blade",
            "steel_dagger_blade",
            "steel_daneaxe_blade",
            "steel_english_poleaxe_head",
            "steel_executioners_sword_blade",
            "steel_falchion_blade",
            "steel_fauchard_head",
            "steel_feder_blade",
            "steel_francisca_axe_blade",
            "steel_french_halberd_head",
            "steel_gallowglass_axe_blade",
            "steel_german_greatsword_blade",
            "steel_glaive_blade",
            "steel_goedendag_blade",
            "steel_grand_falchion_blade",
            "steel_hammer_spear_head",
            "steel_italian_poleaxe_head",
            "steel_king_sword_blade",
            "steel_lance_blade",
            "steel_long_seax_blade",
            "steel_longsword_blade",
            "steel_maciejowski_messer_blade",
            "steel_messer_sword_blade",
            "steel_military_fork_head",
            "steel_parrying_dagger_blade",
            "steel_partisan_head",
            "steel_rapier_blade",
            "steel_rondel_dagger_blade",
            "steel_round_mace_head",
            "steel_sabre_blade",
            "steel_saxon_sword_blade",
            "steel_scimitar_blade",
            "steel_scythe_head",
            "steel_short_seax_blade",
            "steel_short_spear_blade",
            "steel_sickle_blade",
            "steel_sidesword_blade",
            "steel_swiss_halberd_head",
            "steel_swordbreaker_blade",
            "steel_two_handed_evening_star_head",
            "steel_two_handed_messer_blade",
            "steel_voulge_blade",
            "steel_war_axe_blade",
            "steel_war_hammer_head",
            "steel_welsh_guisarme_head",
    };

    private static final String[] ARMOR_PARTS = {
            "avant_knees",
            "burgundian_kettlehat_brim",
            "cabasset_brim",
            "chapel_brim",
            "closed_barbute_visor",
            "early_cabasset_brim",
            "engraved_arms",
            "engraved_close_visor",
            "grilled_visor",
            "late_burgonet_brim",
            "late_kettlehat_brim",
            "light_burgonet_brim",
            "mamluk_brim",
            "morion_brim",
            "sugarloaf_visor",
            "articulated_arms",
            "avant_arms",
            "bicoque_visor",
            "british_armet_visor",
            "close_visor",
            "coat_of_plates_sabatons",
            "coat_of_plates_arms",
            "cuman_captain_visor",
            "english_knight_arms",
            "greenwich_armet_visor",
            "greenwich_arms",
            "heavy_cuirassier_arms",
            "klappvisor_bascinet_visor",
            "kulah_khud_brim",
            "late_bascinet_visor",
            "late_greathelm_visor",
            "lion_visor",
            "milanese_armet_visor",
            "pikeman_sabatons",
            "pikeman_arms",
            "steel_puff_and_slash_arms",
            "sturmhaube_visor",
    };

    public AddonParts() {
        super(EpicKnightsTFC.MODID);
    }

    public static void register() {
        INSTANCE.init();
        for (String name : WEAPON_PARTS) {
            listWeaponParts.add(INSTANCE.addIngredientItem(name, () -> new Item(new Item.Properties())));
        }
        for (String name : ARMOR_PARTS) {
            listArmorParts.add(INSTANCE.addIngredientItem(name, () -> new Item(new Item.Properties())));
        }
    }
}
