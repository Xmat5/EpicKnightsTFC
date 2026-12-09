package dev.xmat5.epicknightstfc.mixin;

import com.magistuarmory.item.armor.ArmorType;
import net.minecraft.world.item.ArmorItem;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.gen.Accessor;

import java.util.EnumMap;

@Mixin(value = ArmorType.class, remap = false)
public interface ArmorTypeAccessor {
    @Accessor(value = "durability", remap = false)
    EnumMap<ArmorItem.Type, Integer> epicknightstfc$getDurability();
}
