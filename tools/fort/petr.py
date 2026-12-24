from scene import *;from pets import *
import sys
def petpass(kinds,h,spp,test=False):
    for k in kinds:
        for mk in(False,True):
            s,cam,_=build(int(h*1.6),h,spp if not mk else 16);light('fairy' if not mk else 'none');root=(0,.05 if k!='turtle' else .09,.112)
            for o in bpy.data.objects:
                if o.name.startswith('bed'):o.is_shadow_catcher=not mk;o.visible_camera=not mk
                else:o.visible_camera=False
                if mk:o.hide_render=True
            make(k,mk,1.0 if not test else .5,root);s.render.film_transparent=True;s.render.image_settings.color_mode='RGBA'
            s.render.use_border=True;s.render.use_crop_to_border=True;s.render.border_min_x=.2;s.render.border_max_x=.8;s.render.border_min_y=.10;s.render.border_max_y=.72
            if mk:s.cycles.use_denoising=False;s.view_settings.view_transform='Raw'
            s.render.filepath=f'/home/claude/fort/pet_{k}{"_m" if mk else ""}.png';bpy.ops.render.render(write_still=True);print('DONE',k,mk,flush=True)
if __name__=='__main__':petpass(sys.argv[3:],int(sys.argv[1]),int(sys.argv[2]))
