"""为 SoDOff iOS 3.31.0 的开发版生成语言资源目录。只在新目录写入语言表、清单和可选登录场景。"""
import argparse, json
from pathlib import Path
import zipfile, re, struct, hashlib
from xml.etree import ElementTree as ET

HERE=Path(__file__).resolve().parent
NAME='LocaleData.zh-cn.xml'
BUNDLE='Payload/SoD.app/Data/resources.assets'
ASSET_SHA256='23afd9036bbe55a025e7e087df900631db17a1f0cbc6aedcaa2edbcabde9b1bc'
LOCALE='RS_DATA/LocaleData.xml'
SOURCE_VERSION='1617087670' # 对应 3.31.0 iOS High 与 Mid 的简体中文资源版本
def check(condition,reason):
    if not condition:
        raise ValueError(reason)
def digest(b):
    return hashlib.sha256(b).hexdigest()
def edit(data,language,scene_size=0):
    check(digest(data)==ASSET_SHA256,'游戏资源版本不同，已停止')
    table=ET.fromstring(language)
    check(table.tag=='LocaleData' and len(table)>7821,'语言表不完整')
    check(all(x.tag=='ls' and x.findtext('l')=='zh-CN' and int(x.findtext('rid'))>0 and x.find('s') is not None for x in table),'检查中文编号和语言')
    key=b'AssetVersionsDO_iOS\x00'
    check(data.count(key)==1,'找不到唯一的 iOS 清单')
    pos=data.index(key)+len(key)+4
    length=struct.unpack_from('<I',data,pos-4)[0]
    check(length==1085,'内置资源清单的长度与目标版本不同')
    base=data[pos:pos+length]
    old=ET.fromstring(base)
    check(old.tag=='AVL' and len(old)==7 and all(a.get('N')!=LOCALE for a in old),'已有中文条目或资源清单不匹配')
    entry=('<A N="'+LOCALE+'"><V L="zh-cn" N="'+SOURCE_VERSION+'" S="'+str(len(language))+'"/></A>').encode()
    head=re.sub(rb'>\s+<',b'><',base[:-6].rstrip())+entry
    check(len(head)<=length-6,'本次新增条目超过清单空间')
    patch=head.ljust(length-6,b' ')+b'</AVL>'
    new=ET.fromstring(patch)
    def attrs(xs):
        return [(a.attrib,[v.attrib for v in a]) for a in xs]
    check(attrs(old)==attrs(new[:-1]),'原有资源条目发生变化')
    check(new[-1].get('N')==LOCALE and new[-1][0].attrib=={'N':SOURCE_VERSION,'S':str(len(language)),'L':'zh-cn'},'中文条目不匹配')
    if scene_size:
        # 临时开发副本使用同一份 3.31.0 的 iOS 资源索引。
        before=b'<V L="" N="2103335532" S="4278213" />'
        after=('<V L="" N="1357620099" S="'+str(scene_size)+'" />').encode()
        check(patch.count(before)==1 and len(before)==len(after),'登录场景元数据不匹配')
        patch=patch.replace(before,after)
        scene=ET.fromstring(patch).find("./A[@N='RS_SCENE/logindm']/V")
        check(scene is not None and scene.get('S')==str(scene_size),'登录场景清单回读失败')
    result=data[:pos]+patch+data[pos+length:]
    check(len(result)==len(data),'Unity 资源长度异常')
    return result
BASE = '99ceecb2fcb6665490def9ed326f94fed51eea8c8476b33e4ad272d22f4273fc'

def apply_locale(raw):
    check(digest(raw) == BASE, '原始简中表版本不符，请使用未修改的 iOS 3.31.0 资源')
    root = ET.fromstring(raw)
    changes = json.loads((HERE/'zh-CN.json').read_text(encoding='utf8'))
    for item in root:
        rid = item.findtext('rid')
        if rid in changes:
            item.find('s').text = changes.pop(rid)
    for rid, text in changes.items():
        item = ET.SubElement(root, 'ls')
        for key, value in [('rid',rid),('s',text),('l','zh-CN'),('cid','1'),('pid','1')]:
            ET.SubElement(item,key).text = value
    ET.indent(root, space='    ')
    xml = ET.tostring(root, encoding='unicode', short_empty_elements=False)
    return ('<?xml version="1.0"?>\n'+xml+'\n').replace('\r\n','\n').replace('\n','\r\n').encode()

def patch_ui(path, selection=False):
    import UnityPy
    data = path.read_bytes()
    ids = json.loads((HERE/"ui.json").read_text()).get(digest(data), {})
    check(len(ids)==(13 if selection else 16), '界面资源版本或类型不符')
    scene = UnityPy.load(data)
    def objects(bundle):
        return {(o.assets_file.name,o.path_id):o.get_raw_data() for o in bundle.objects}
    expected = objects(scene)
    for obj in scene.objects:
        if not selection and obj.assets_file.name!='BuildPlayer-LoginDM':
            continue
        rid = ids.pop(str(obj.path_id),None)
        if rid is None:
            continue
        fields = obj.read_typetree()
        check(fields['mTextID']==0 and obj.get_raw_data()[-4:]==bytes(4),'已有文字编号')
        key = (obj.assets_file.name,obj.path_id)
        expected[key] = expected[key][:-4]+struct.pack('<I',rid)
        obj.save_typetree(dict(fields,mTextID=rid))
    check(not ids,'界面标签不完整')
    result = scene.file.save(packer='lz4')
    after = UnityPy.load(result)
    check(objects(after)==expected and list(scene.file.files)==list(after.file.files),'界面回读失败')
    for name,obj in scene.file.files.items():
        if not hasattr(obj,'objects'):
            check(obj.bytes==after.file.files[name].bytes,'附属文件发生变化')
    return result

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('original',type=Path,help='原始 LocaleData.zh-cn.xml')
    parser.add_argument('output',type=Path,help='尚不存在的目录')
    parser.add_argument('--ipa',type=Path)
    parser.add_argument('--login',type=Path)
    parser.add_argument('--selection',type=Path)
    args = parser.parse_args()
    language = apply_locale(args.original.read_bytes())
    files = {'Data/Raw/data/'+NAME:language}
    login = b''
    if args.login:
        login = patch_ui(args.login)
        files['Data/Raw/scene/logindm'] = login
    if args.selection:
        files['ui/pfuiftuedragonselection/__data'] = patch_ui(args.selection,True)
    if args.ipa:
        with zipfile.ZipFile(args.ipa) as archive:
            check(archive.getinfo(BUNDLE).file_size==12680140,'IPA 资源不匹配')
            files['Data/resources.assets'] = edit(archive.read(BUNDLE),language,len(login))
    args.output.mkdir(parents=True,exist_ok=False)
    for name,data in files.items():
        path = args.output/name
        path.parent.mkdir(parents=True,exist_ok=True)
        with path.open('xb') as stream:
            stream.write(data)
        check(path.read_bytes()==data,'写入校验失败')
        print(digest(data),name)

if __name__ == '__main__':
    main()
