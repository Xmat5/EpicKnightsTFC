package dev.xmat5.epicknightstfc.misc;

import net.neoforged.neoforge.event.BuildCreativeModeTabContentsEvent;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import dev.xmat5.epicknightstfc.EpicKnightsTFC;
import dev.xmat5.epicknightstfc.item.ModdedItems;
import net.minecraft.world.item.*;
import net.minecraft.core.registries.Registries;

@EventBusSubscriber(modid = EpicKnightsTFC.MODID)
public class ExtendedCreativeTabs {

    @SubscribeEvent
    public static void buildTabContentsVanilla(BuildCreativeModeTabContentsEvent tabData) {
        if (tabData.getTabKey() == CreativeModeTabs.INGREDIENTS) {
            TabEntries.add(tabData, ModdedItems.SILVER_TEMPLATE.get());
            TabEntries.add(tabData, ModdedItems.STERLING_SILVER_TEMPLATE.get());
            TabEntries.add(tabData, ModdedItems.BRASS_TEMPLATE.get());
            TabEntries.add(tabData, ModdedItems.ROSE_GOLD_TEMPLATE.get());
            TabEntries.add(tabData, ModdedItems.BRONZE_TEMPLATE.get());
            TabEntries.add(tabData, ModdedItems.BISMUTH_BRONZE_TEMPLATE.get());
            TabEntries.add(tabData, ModdedItems.BLACK_BRONZE_TEMPLATE.get());
            TabEntries.add(tabData, ModdedItems.TIN_TEMPLATE.get());
            TabEntries.add(tabData, ModdedItems.BLACK_STEEL_CHAINMAIL.get());
        }
    }
}
