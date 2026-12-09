package dev.xmat5.epicknightstfc.misc;

import net.neoforged.fml.ModList;
import com.magistuarmory.EpicKnights;
import com.magistuarmory.antiquelegacy.item.AddonItems;
import com.magistuarmory.item.DyeableArmorDecorationItem;
import com.magistuarmory.item.MedievalShieldItem;
import com.magistuarmory.item.MedievalWeaponItem;
import com.magistuarmory.item.ModItems;
import com.magistuarmory.item.armor.DyeableWearableArmorDecorationItem;
import com.magistuarmory.item.armor.MedievalArmorItem;
import com.magistuarmory.item.armor.WearableArmorDecorationItem;
import dev.architectury.registry.registries.RegistrySupplier;
import net.minecraft.resources.ResourceKey;
import net.minecraft.resources.ResourceLocation;
import net.neoforged.neoforge.event.BuildCreativeModeTabContentsEvent;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import dev.xmat5.epicknightstfc.EpicKnightsTFC;

import dev.xmat5.epicknightstfc.item.AntiqueItems;

import net.minecraft.world.item.*;
import net.neoforged.neoforge.registries.DeferredHolder;
import net.minecraft.core.registries.Registries;
import net.minecraft.network.chat.Component;
import dev.xmat5.epicknightstfc.item.ModdedItems;
import dev.xmat5.epicknightstfc.item.ModelledItems;

import java.util.Collections;

import static com.magistuarmory.misc.ModCreativeTabs.ARMOR_DECORATIONS_RESOURCE_KEY;
import static dev.xmat5.epicknightstfc.item.AntiqueItems.*;

@EventBusSubscriber(modid = EpicKnightsTFC.MODID)
public class AntiqueTab {
    public static final ResourceKey<CreativeModeTab> ARMOR_DECORATIONS_RESOURCE_KEY = ResourceKey.create(Registries.CREATIVE_MODE_TAB, ResourceLocation.fromNamespaceAndPath(EpicKnights.ID, "armor_decorations"));
    public static final ResourceKey<CreativeModeTab> PARTICULAR_WEAPONS_RESOURCE_KEY = ResourceKey.create(Registries.CREATIVE_MODE_TAB, ResourceLocation.fromNamespaceAndPath(EpicKnights.ID, "particular_weapons"));

    @SubscribeEvent
    public static void buildTabContents(BuildCreativeModeTabContentsEvent tabData) {
        if (ModList.get().isLoaded("antiquelegacy")) {
            if (tabData.getTabKey() == CreativeTab.KOTF_ARMOR.getKey()) {
                for (RegistrySupplier<? extends MedievalArmorItem> item: AntiqueItems.listArmorBismuthBronze) {
                    TabEntries.before(tabData, ModelledItems.SILVER_STEEL_ARMET_WITH_PLUME_SUPPLIER.get(), item.get().getDefaultInstance());
                }
                for (RegistrySupplier<? extends MedievalArmorItem> item: AntiqueItems.listArmorBlackBronze) {
                    TabEntries.before(tabData, ModelledItems.SILVER_STEEL_ARMET_WITH_PLUME_SUPPLIER.get(), item.get().getDefaultInstance());
                }
            }
        }
    }
    @SubscribeEvent
    public static void bildTabContents(BuildCreativeModeTabContentsEvent tabData) {
        if (ModList.get().isLoaded("antiquelegacy")) {
            if (tabData.getTabKey() == CreativeTab.KOTF_PARTS.getKey()) {
                for (RegistrySupplier<Item> item: AntiqueItems.listBronzeParts) {
                    TabEntries.add(tabData, item.get());}
                for (RegistrySupplier<Item> item: AntiqueItems.listBismuthBronzeParts) {
                    TabEntries.add(tabData, item.get());
                }
                for (RegistrySupplier<Item> item: AntiqueItems.listBlackBronzeParts) {
                    TabEntries.add(tabData, item.get());}

                for (RegistrySupplier<Item> item: AntiqueItems.listIronParts) {
                    TabEntries.add(tabData, item.get());}

            }
            else if (tabData.getTabKey() == CreativeTab.KOTF_ARMOR_PARTS.getKey()) {
                for (RegistrySupplier<Item> item : listArmorParts) {
                    TabEntries.before(tabData, ModdedItems.BASCINET_VISOR.get().getDefaultInstance(), item.get().getDefaultInstance());
                }
            }
        }
    }
    @SubscribeEvent
    public static void buildTabContentsDeco(BuildCreativeModeTabContentsEvent tabData) {
        if (ModList.get().isLoaded("antiquelegacy")) {
            if (tabData.getTabKey() == ARMOR_DECORATIONS_RESOURCE_KEY) {
                TabEntries.add(tabData, BISMUTH_BRONZE_HORNS_DECORATION.get());
                TabEntries.add(tabData, BISMUTH_BRONZE_SMALL_WINGS_DECORATION.get());
                for (RegistrySupplier<DyeableArmorDecorationItem> item: AntiqueItems.listDecoBismuthBronze) {
                    TabEntries.add(tabData, item.get());
                }
                TabEntries.add(tabData, BISMUTH_BRONZE_LEFT_GLADIATOR_SHOULDER_PAD_DECORATION.get());
                TabEntries.add(tabData, BISMUTH_BRONZE_RIGHT_GLADIATOR_SHOULDER_PAD_DECORATION.get());
                TabEntries.add(tabData, BISMUTH_BRONZE_LEFT_HAND_MANIKA_DECORATION.get());
                TabEntries.add(tabData, BISMUTH_BRONZE_RIGHT_HAND_MANIKA_DECORATION.get());
                TabEntries.add(tabData, BLACK_BRONZE_HORNS_DECORATION.get());
                TabEntries.add(tabData, BLACK_BRONZE_SMALL_WINGS_DECORATION.get());
                for (RegistrySupplier<DyeableArmorDecorationItem> item: AntiqueItems.listDecoBlackBronze) {
                    TabEntries.add(tabData, item.get());
                }
                TabEntries.add(tabData, BLACK_BRONZE_LEFT_GLADIATOR_SHOULDER_PAD_DECORATION.get());
                TabEntries.add(tabData, BLACK_BRONZE_RIGHT_GLADIATOR_SHOULDER_PAD_DECORATION.get());
                TabEntries.add(tabData, BLACK_BRONZE_LEFT_HAND_MANIKA_DECORATION.get());
                TabEntries.add(tabData, BLACK_BRONZE_RIGHT_HAND_MANIKA_DECORATION.get());
                for (RegistrySupplier<WearableArmorDecorationItem> item: AntiqueItems.listDeco) {
                    TabEntries.after(tabData, AddonItems.GOLDEN_LAUREL_WREATH_DECORATION.get().getDefaultInstance(), item.get().getDefaultInstance());
                }
            }
        }
    }
    @SubscribeEvent
    public static void builtTabContents(BuildCreativeModeTabContentsEvent tabData) {
        if (ModList.get().isLoaded("antiquelegacy")) {
            if (tabData.getTabKey() == CreativeTab.KOTF_SHIELDS.getKey()) {
                for (RegistrySupplier<MedievalShieldItem> item: AntiqueItems.listShields) {
                    TabEntries.before(tabData, ModelledItems.ELLIPTICAL_SHIELD.get().getDefaultInstance(), item.get().getDefaultInstance());
                }
            }
        }
    }
    @SubscribeEvent
    public static void buildedTabContents(BuildCreativeModeTabContentsEvent tabData) {
        if (ModList.get().isLoaded("antiquelegacy")) {
            if (tabData.getTabKey() == CreativeTab.KOTF_WEAPONS.getKey()) {
                for (RegistrySupplier<MedievalWeaponItem> item: listBismuthBronzeWeapons) {
                    TabEntries.before(tabData, ModdedItems.BISMUTH_BRONZE_BASTARDSWORD.get().getDefaultInstance(), item.get().getDefaultInstance());
                }
                for (RegistrySupplier<MedievalWeaponItem> item: listBlackBronzeWeapons) {
                    TabEntries.before(tabData, ModdedItems.BLACK_BRONZE_BASTARDSWORD.get().getDefaultInstance(), item.get().getDefaultInstance());
                }
            } else if (tabData.getTabKey() == PARTICULAR_WEAPONS_RESOURCE_KEY) {
                for (RegistrySupplier<MedievalWeaponItem> item: listBronzeWeapons) {
                    TabEntries.before(tabData, AddonItems.IRON_ANTIQUE_DAGGER.get().getDefaultInstance(), item.get().getDefaultInstance());
                }
                TabEntries.before(tabData, AddonItems.IRON_ANTIQUE_DAGGER.get().getDefaultInstance(), IRON_BLACK_BRONZE_ANTIQUE_DAGGER.get().getDefaultInstance());
                TabEntries.before(tabData, IRON_BLACK_BRONZE_ANTIQUE_DAGGER.get().getDefaultInstance(), IRON_BLACK_BRONZE_ANTIQUE_SWORD.get().getDefaultInstance());
                TabEntries.before(tabData, IRON_BLACK_BRONZE_ANTIQUE_SWORD.get().getDefaultInstance(), IRON_BLACK_BRONZE_CELTIC_SWORD.get().getDefaultInstance());
                TabEntries.before(tabData, IRON_BLACK_BRONZE_CELTIC_SWORD.get().getDefaultInstance(), IRON_BISMUTH_BRONZE_ANTIQUE_DAGGER.get().getDefaultInstance());
                TabEntries.before(tabData, IRON_BISMUTH_BRONZE_ANTIQUE_DAGGER.get().getDefaultInstance(), IRON_BISMUTH_BRONZE_ANTIQUE_SWORD.get().getDefaultInstance());
                TabEntries.before(tabData, IRON_BISMUTH_BRONZE_ANTIQUE_SWORD.get().getDefaultInstance(), IRON_BISMUTH_BRONZE_CELTIC_SWORD.get().getDefaultInstance());
            }
        }
    }
    @SubscribeEvent
    public static void buildTabContentsVanilla(BuildCreativeModeTabContentsEvent tabData) {
        if (tabData.getTabKey() == CreativeModeTabs.INGREDIENTS) {
            TabEntries.after(tabData, AddonItems.IRON_LAMELLAR_ROWS.get().getDefaultInstance(), SMALL_BLACK_BRONZE_PLATE.get().getDefaultInstance());
            TabEntries.after(tabData, SMALL_BLACK_BRONZE_PLATE.get().getDefaultInstance(), BLACK_BRONZE_PLATE.get().getDefaultInstance());
            TabEntries.after(tabData, BLACK_BRONZE_PLATE.get().getDefaultInstance(), BLACK_BRONZE_LAMELLAR_ROWS.get().getDefaultInstance());
            TabEntries.after(tabData, BLACK_BRONZE_LAMELLAR_ROWS.get().getDefaultInstance(), BLACK_BRONZE_NUGGET.get().getDefaultInstance());
            TabEntries.after(tabData, BLACK_BRONZE_NUGGET.get().getDefaultInstance(), SMALL_BISMUTH_BRONZE_PLATE.get().getDefaultInstance());
            TabEntries.after(tabData, SMALL_BISMUTH_BRONZE_PLATE.get().getDefaultInstance(), BISMUTH_BRONZE_PLATE.get().getDefaultInstance());
            TabEntries.after(tabData, BISMUTH_BRONZE_PLATE.get().getDefaultInstance(), BISMUTH_BRONZE_LAMELLAR_ROWS.get().getDefaultInstance());
            TabEntries.after(tabData, BISMUTH_BRONZE_LAMELLAR_ROWS.get().getDefaultInstance(), BISMUTH_BRONZE_NUGGET.get().getDefaultInstance());
        }
    }

    @SubscribeEvent
    public static void buildTabContentsDecoCrowns(BuildCreativeModeTabContentsEvent tabData) {
        if (tabData.getTabKey() == ARMOR_DECORATIONS_RESOURCE_KEY) {
            for (RegistrySupplier<DyeableWearableArmorDecorationItem> item: ModelledItems.listCrownDeco) {
                TabEntries.after(tabData, ModItems.CROWN_DECORATION.get().getDefaultInstance(), item.get().getDefaultInstance());
            }
            for (RegistrySupplier<WearableArmorDecorationItem> item: ModelledItems.listMinicrownDeco) {
                TabEntries.after(tabData, ModItems.MINICROWN_DECORATION.get().getDefaultInstance(), item.get().getDefaultInstance());
            }
        }
    }

}
