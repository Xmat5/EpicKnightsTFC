package dev.xmat5.epicknightstfc.item.armor;

import dev.architectury.registry.registries.DeferredRegister;
import dev.xmat5.epicknightstfc.EpicKnightsTFC;
import net.minecraft.core.registries.Registries;
import net.minecraft.world.item.ArmorMaterial;

public final class ModArmorMaterials {
    public static final DeferredRegister<ArmorMaterial> ARMOR_MATERIALS = DeferredRegister.create(EpicKnightsTFC.MODID, Registries.ARMOR_MATERIAL);

    private ModArmorMaterials() {
    }
}
