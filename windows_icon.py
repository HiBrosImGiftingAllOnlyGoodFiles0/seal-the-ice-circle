"""Build a Windows icon from the unmodified launcher artwork, then verify PE frames."""
from pathlib import Path
from io import BytesIO
from PIL import Image, ImageOps

SIZES = (16, 20, 24, 32, 40, 48, 64, 96, 128, 256)


def create_icon(folder):
    with Image.open(folder/'icon.png') as original:
        image=ImageOps.exif_transpose(original).convert('RGBA')
        fitted=ImageOps.contain(image,(256,256),method=Image.Resampling.LANCZOS)
    square=Image.new('RGBA',(256,256))
    square.alpha_composite(fitted,((256-fitted.width)//2,(256-fitted.height)//2))
    output=folder/'icon.ico'
    square.save(output,format='ICO',sizes=[(n,n) for n in SIZES])
    return output


def check_exe(executable, icon):
    import pefile
    with Image.open(icon) as ico:
        expected={n:ico.ico.getimage((n,n)).convert('RGBA').tobytes() for n in SIZES}
    with pefile.PE(str(executable),fast_load=True) as pe:
        pe.parse_data_directories(directories=[pefile.DIRECTORY_ENTRY['IMAGE_DIRECTORY_ENTRY_RESOURCE']])
        entries={entry.id:entry for entry in pe.DIRECTORY_ENTRY_RESOURCE.entries}
        assert 14 in entries, 'RT_GROUP_ICON missing'
        frames={}
        for frame in entries[3].directory.entries:
            record=frame.directory.entries[0].data.struct
            with Image.open(BytesIO(pe.get_data(record.OffsetToData,record.Size))) as im:
                assert im.width==im.height
                frames[im.width]=im.convert('RGBA').tobytes()
        if frames!=expected:
            raise ValueError('Embedded icon does not match launcher/icon.ico')
        print('Verified EXE icon sizes:',sorted(frames))


if __name__=='__main__':
    create_icon(Path(__file__).resolve().parent/'launcher')
