package dev.xmat5.epicknightstfc.client;

import dev.xmat5.epicknightstfc.item.AntiqueItems;
import dev.xmat5.epicknightstfc.item.ModelledItems;

public final class ClientInit {
    private ClientInit() {
    }

    public static void init() {
        ModModel.INSTANCE.init(ModelledItems.INSTANCE);
        AntiqueModels.INSTANCE.init(AntiqueItems.INSTANCE);
    }
}
