package dev.xmat5.epicknightstfc.misc;

import com.mojang.logging.LogUtils;
import dev.xmat5.epicknightstfc.EpicKnightsTFC;
import net.minecraft.core.component.DataComponents;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.neoforged.neoforge.event.ModifyDefaultComponentsEvent;

import java.lang.reflect.Method;
import java.util.List;

public class OpenHelms {
    public static final String MODID = "epicknights_open_helms";
    private static final String TOGGLE_CLASS = "kameker.ek_open_helms_nf.HelmetToggleHandler";
    private static final List<String> CLOSED_NAMESPACES = List.of("magistuarmory", EpicKnightsTFC.ADDON_ID);

    public static void matchDurability(ModifyDefaultComponentsEvent event) {
        Method toggle;
        try {
            toggle = Class.forName(TOGGLE_CLASS).getMethod("toggle", ItemStack.class);
        } catch (ReflectiveOperationException e) {
            LogUtils.getLogger().error("Epic Knights TFC could not find the Open Helms helmet list, so open helmets keep their own durability", e);
            return;
        }
        int matched = 0;
        for (Item closed : BuiltInRegistries.ITEM) {
            if (!CLOSED_NAMESPACES.contains(BuiltInRegistries.ITEM.getKey(closed).getNamespace())) {
                continue;
            }
            Integer max = closed.components().get(DataComponents.MAX_DAMAGE);
            if (max == null) {
                continue;
            }
            ItemStack open;
            try {
                open = (ItemStack) toggle.invoke(null, new ItemStack(closed));
            } catch (ReflectiveOperationException e) {
                LogUtils.getLogger().error("Epic Knights TFC could not read the open version of {}", BuiltInRegistries.ITEM.getKey(closed), e);
                continue;
            }
            if (open == null || open.isEmpty()) {
                continue;
            }
            event.modify(open.getItem(), patch -> patch.set(DataComponents.MAX_DAMAGE, max));
            matched++;
        }
        LogUtils.getLogger().info("Epic Knights TFC matched the durability of {} open helmets to their closed versions", matched);
    }
}
