package dev.xmat5.epicknightstfc.misc;

import dev.xmat5.epicknightstfc.EpicKnightsTFC;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.packs.PackType;
import net.minecraft.server.packs.repository.Pack;
import net.minecraft.server.packs.repository.PackSource;
import net.neoforged.neoforge.event.AddPackFindersEvent;

public class RPLoader {
    public static void onPackFinder(AddPackFindersEvent event) {
        if (event.getPackType() == PackType.CLIENT_RESOURCES) {
            event.addPackFinders(ResourceLocation.fromNamespaceAndPath(EpicKnightsTFC.MODID, "resourcepacks/overrides"), PackType.CLIENT_RESOURCES, Component.literal("Epic Knights TFC Resources"), PackSource.BUILT_IN, true, Pack.Position.TOP);
        }
    }
}
