package dev.xmat5.epicknightstfc.misc;

import it.unimi.dsi.fastutil.objects.ObjectSortedSet;
import net.minecraft.world.item.CreativeModeTab;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.ItemLike;
import net.neoforged.neoforge.event.BuildCreativeModeTabContentsEvent;

public final class TabEntries {
    private TabEntries() {
    }

    public static void add(BuildCreativeModeTabContentsEvent event, ItemLike item) {
        place(event, null, new ItemStack(item), true);
    }

    public static void after(BuildCreativeModeTabContentsEvent event, ItemStack anchor, ItemStack stack) {
        place(event, anchor, stack, true);
    }

    public static void before(BuildCreativeModeTabContentsEvent event, ItemStack anchor, ItemStack stack) {
        place(event, anchor, stack, false);
    }

    private static void place(BuildCreativeModeTabContentsEvent event, ItemStack anchor, ItemStack stack, boolean after) {
        put(event, event.getParentEntries(), CreativeModeTab.TabVisibility.PARENT_TAB_ONLY, anchor, stack, after);
        put(event, event.getSearchEntries(), CreativeModeTab.TabVisibility.SEARCH_TAB_ONLY, anchor, stack, after);
    }

    private static void put(BuildCreativeModeTabContentsEvent event, ObjectSortedSet<ItemStack> entries, CreativeModeTab.TabVisibility visibility, ItemStack anchor, ItemStack stack, boolean after) {
        if (entries.contains(stack)) {
            return;
        }
        if (anchor == null || !entries.contains(anchor)) {
            event.accept(stack, visibility);
        } else if (after) {
            event.insertAfter(anchor, stack, visibility);
        } else {
            event.insertBefore(anchor, stack, visibility);
        }
    }
}
