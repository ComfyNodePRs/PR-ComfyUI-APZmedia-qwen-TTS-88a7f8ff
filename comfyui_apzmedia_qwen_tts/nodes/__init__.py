"""Register all APZmedia Qwen TTS nodes."""

from .audio_saver import APZmedia_AudioSaver
from .custom_voice_generate import APZmedia_CustomVoiceGenerate
from .model_loader import APZmedia_ModelLoader
from .segmented_generate import APZmedia_SegmentedGenerate
from .voice_clone_generate import APZmedia_VoiceCloneGenerate
from .voice_design import APZmedia_VoiceDesign
from .voice_design_generate import APZmedia_VoiceDesignGenerate
from .voice_library_list import APZmedia_VoiceLibraryList
from .voice_library_loader import APZmedia_VoiceLibraryLoader
from .voice_library_save import APZmedia_VoiceLibrarySave

NODE_CLASS_MAPPINGS = {
    "APZmedia_ModelLoader": APZmedia_ModelLoader,
    "APZmedia_VoiceDesign": APZmedia_VoiceDesign,
    "APZmedia_VoiceDesignGenerate": APZmedia_VoiceDesignGenerate,
    "APZmedia_CustomVoiceGenerate": APZmedia_CustomVoiceGenerate,
    "APZmedia_VoiceCloneGenerate": APZmedia_VoiceCloneGenerate,
    "APZmedia_VoiceLibrarySave": APZmedia_VoiceLibrarySave,
    "APZmedia_VoiceLibraryLoader": APZmedia_VoiceLibraryLoader,
    "APZmedia_VoiceLibraryList": APZmedia_VoiceLibraryList,
    "APZmedia_SegmentedGenerate": APZmedia_SegmentedGenerate,
    "APZmedia_AudioSaver": APZmedia_AudioSaver,
}

NODE_DISPLAY_NAME_MAPPINGS = {
    "APZmedia_ModelLoader": "APZmedia: Model Loader",
    "APZmedia_VoiceDesign": "APZmedia: Voice Design",
    "APZmedia_VoiceDesignGenerate": "APZmedia: Voice Design Generate",
    "APZmedia_CustomVoiceGenerate": "APZmedia: Custom Voice Generate",
    "APZmedia_VoiceCloneGenerate": "APZmedia: Voice Clone Generate",
    "APZmedia_VoiceLibrarySave": "APZmedia: Voice Library Save",
    "APZmedia_VoiceLibraryLoader": "APZmedia: Voice Library Loader",
    "APZmedia_VoiceLibraryList": "APZmedia: Voice Library List",
    "APZmedia_SegmentedGenerate": "APZmedia: Segmented Generate",
    "APZmedia_AudioSaver": "APZmedia: Audio Saver",
}
