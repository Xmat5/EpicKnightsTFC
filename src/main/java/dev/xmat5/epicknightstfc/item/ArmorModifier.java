package dev.xmat5.epicknightstfc.item;

import com.magistuarmory.item.armor.ArmorType;
import dev.xmat5.epicknightstfc.mixin.ArmorTypeAccessor;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.item.ArmorItem;
import net.minecraft.world.item.ArmorMaterial;

import java.util.EnumMap;
import java.util.Map;
import java.util.concurrent.ConcurrentHashMap;

public class ArmorModifier {
    private record Values(int bootsDefense, int leggingsDefense, int chestplateDefense, int helmetDefense, float toughness) {
    }

    private static final Map<ResourceLocation, Values> OVERRIDES = new ConcurrentHashMap<>();
    private static final Map<ResourceLocation, EnumMap<ArmorItem.Type, Integer>> DURABILITY = new ConcurrentHashMap<>();
    private static final Map<ResourceLocation, ArmorType> CONSTRUCTED = new ConcurrentHashMap<>();

    public static void modifyArmorType(ArmorType armorType,
                                       int bootsDurability, int leggingsDurability, int chestplateDurability, int helmetDurability,
                                       int bootsDefense, int leggingsDefense, int chestplateDefense, int helmetDefense, float toughness) {
        EnumMap<ArmorItem.Type, Integer> durability = new EnumMap<>(ArmorItem.Type.class);
        durability.put(ArmorItem.Type.BOOTS, bootsDurability);
        durability.put(ArmorItem.Type.LEGGINGS, leggingsDurability);
        durability.put(ArmorItem.Type.CHESTPLATE, chestplateDurability);
        durability.put(ArmorItem.Type.BODY, chestplateDurability);
        durability.put(ArmorItem.Type.HELMET, helmetDurability);
        ResourceLocation id = armorType.getLocation();
        DURABILITY.put(id, durability);
        OVERRIDES.put(id, new Values(bootsDefense, leggingsDefense, chestplateDefense, helmetDefense, toughness));
        applyDurability(armorType);
    }

    public static void copyArmorType(ArmorType source, ResourceLocation target) {
        ResourceLocation id = source.getLocation();
        Values values = OVERRIDES.get(id);
        EnumMap<ArmorItem.Type, Integer> durability = DURABILITY.get(id);
        if (values == null || durability == null) {
            return;
        }
        OVERRIDES.put(target, values);
        DURABILITY.put(target, new EnumMap<>(durability));
        ArmorType constructed = CONSTRUCTED.get(target);
        if (constructed != null) {
            applyDurability(constructed);
        }
    }

    public static void onConstructed(ArmorType armorType) {
        CONSTRUCTED.put(armorType.getLocation(), armorType);
        applyDurability(armorType);
    }

    private static void applyDurability(ArmorType armorType) {
        EnumMap<ArmorItem.Type, Integer> durability = DURABILITY.get(armorType.getLocation());
        if (durability != null) {
            ((ArmorTypeAccessor) (Object) armorType).epicknightstfc$getDurability().putAll(durability);
        }
    }

    public static ArmorMaterial apply(ResourceLocation id, ArmorMaterial material) {
        Values values = OVERRIDES.get(id);
        if (values == null) {
            return material;
        }
        EnumMap<ArmorItem.Type, Integer> defense = new EnumMap<>(ArmorItem.Type.class);
        defense.putAll(material.defense());
        defense.put(ArmorItem.Type.BOOTS, values.bootsDefense());
        defense.put(ArmorItem.Type.LEGGINGS, values.leggingsDefense());
        defense.put(ArmorItem.Type.CHESTPLATE, values.chestplateDefense());
        defense.put(ArmorItem.Type.BODY, values.chestplateDefense());
        defense.put(ArmorItem.Type.HELMET, values.helmetDefense());
        return new ArmorMaterial(defense, material.enchantmentValue(), material.equipSound(), material.repairIngredient(), material.layers(), values.toughness(), material.knockbackResistance());
    }
}
