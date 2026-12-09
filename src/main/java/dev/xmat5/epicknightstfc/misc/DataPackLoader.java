package dev.xmat5.epicknightstfc.misc;

import dev.xmat5.epicknightstfc.EpicKnightsTFC;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.packs.PackType;
import net.minecraft.server.packs.repository.Pack;
import net.minecraft.server.packs.repository.PackSource;
import net.neoforged.fml.ModList;
import net.neoforged.neoforge.event.AddPackFindersEvent;

public class DataPackLoader {
    public static void onPackFinder(AddPackFindersEvent event) {
        if (event.getPackType() != PackType.SERVER_DATA) {
            return;
        }
        boolean addon = ModList.get().isLoaded(EpicKnightsTFC.ADDON_ID);
        boolean openHelms = ModList.get().isLoaded(OpenHelms.MODID);
        if (addon) {
            add(event, "datapacks/addon", "Epic Knights TFC: Epic Knights: Addon support");
        }
        if (openHelms) {
            add(event, "datapacks/open_helms", "Epic Knights TFC: Epic Knights: Open Helms support");
        }
        if (addon && openHelms) {
            add(event, "datapacks/open_helms_addon", "Epic Knights TFC: Epic Knights: Open Helms with Addon support");
        }
    }

    private static void add(AddPackFindersEvent event, String path, String name) {
        event.addPackFinders(ResourceLocation.fromNamespaceAndPath(EpicKnightsTFC.MODID, path), PackType.SERVER_DATA, Component.literal(name), PackSource.BUILT_IN, true, Pack.Position.TOP);
    }
}
