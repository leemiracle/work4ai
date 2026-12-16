university_enrollment: [Transform] Converted IF-ELSE chain/siblings to SWITCH at line 1017

After
```c
switch (bytes._3_1_) {
    case '%':
        bytes_1._3_1_ = 0x25;


      in_stack_ffffff78 = (int *)((int)&bytes_1 + 3);


      in_stack_ffffff80 = local_38;


      cgc_transmit(in_stack_00000004,in_stack_ffffff78,1);
        break;
    case 'X':
        min = min | 2;


LAB_0001340d:


      in_stack_ffffff78 = (int *)*ppcStack_30;


      ppcStack_30 = ppcStack_30 + 1;


      ap = (va_list)in_stack_ffffff78;


      cgc_output_number_printf((int)in_stack_ffffff78,0x10,auint,min,in_stack_ffffff88);


      in_stack_ffffff80 = (undefined1 *)auint;
        break;
    case 'c':
        bytes_4._3_1_ = SUB41(*ppcStack_30,0);


      in_stack_ffffff78 = (int *)((int)&bytes_4 + 3);


      in_stack_ffffff80 = local_50;


      ppcStack_30 = ppcStack_30 + 1;


      aint._3_1_ = bytes_4._3_1_;


      cgc_transmit(in_stack_00000004,in_stack_ffffff78,1);
        break;
    case 'd':
        ppcVar3 = ppcStack_30 + 1;


      i = (int)*ppcStack_30;


      ppcStack_30 = ppcVar3;


      if (i < 0) {


        bytes_3._3_1_ = 0x2d;


        cgc_transmit(in_stack_00000004,(int)&bytes_3 + 3,1,local_48);


        i = -i;


      }


      in_stack_ffffff78 = (int *)i;


      cgc_output_number_printf(i,10,auint,min,in_stack_ffffff88);


      in_stack_ffffff80 = (undefined1 *)auint;
        break;
    case 's':
        pcStack_10 = *ppcStack_30;


      bytes._3_1_ = 0x73;


      ppcStack_30 = ppcStack_30 + 1;


      for (n = 0; iVar2 = n, cVar1 = cgc_strlen((char *)in_stack_ffffff78), (uint)iVar2 < cVar1;


          n = n + 1) {


        bytes_2._3_1_ = pcStack_10[n];


        in_stack_ffffff78 = (int *)((int)&bytes_2 + 3);


        in_stack_ffffff80 = local_40;


        cgc_transmit(in_stack_00000004,in_stack_ffffff78,1);


      }
        break;
    case 'u':
        in_stack_ffffff78 = (int *)*ppcStack_30;


      ppcStack_30 = ppcStack_30 + 1;


      ap = (va_list)in_stack_ffffff78;


      cgc_output_number_printf((int)in_stack_ffffff78,10,auint,min,in_stack_ffffff88);


      in_stack_ffffff80 = (undefined1 *)auint;
        break;
    default:
        if (bytes._3_1_ == 'x') goto LAB_0001340d;


      in_stack_ffffff78 = (int *)((int)&bytes_5 + 3);


      in_stack_ffffff80 = local_58;


      bytes_5._3_1_ = bytes._3_1_;


      cgc_transmit(in_stack_00000004,in_stack_ffffff78,1);
        break;
}
```

Before
```c
    if (bytes._3_1_ == '%') {

      bytes_1._3_1_ = 0x25;

      in_stack_ffffff78 = (int *)((int)&bytes_1 + 3);

      in_stack_ffffff80 = local_38;

      cgc_transmit(in_stack_00000004,in_stack_ffffff78,1);

    }

    else if (bytes._3_1_ == 'X') {

      min = min | 2;

LAB_0001340d:

      in_stack_ffffff78 = (int *)*ppcStack_30;

      ppcStack_30 = ppcStack_30 + 1;

      ap = (va_list)in_stack_ffffff78;

      cgc_output_number_printf((int)in_stack_ffffff78,0x10,auint,min,in_stack_ffffff88);

      in_stack_ffffff80 = (undefined1 *)auint;

    }

    else if (bytes._3_1_ == 'c') {

      bytes_4._3_1_ = SUB41(*ppcStack_30,0);

      in_stack_ffffff78 = (int *)((int)&bytes_4 + 3);

      in_stack_ffffff80 = local_50;

      ppcStack_30 = ppcStack_30 + 1;

      aint._3_1_ = bytes_4._3_1_;

      cgc_transmit(in_stack_00000004,in_stack_ffffff78,1);

    }

    else if (bytes._3_1_ == 'd') {

      ppcVar3 = ppcStack_30 + 1;

      i = (int)*ppcStack_30;

      ppcStack_30 = ppcVar3;

      if (i < 0) {

        bytes_3._3_1_ = 0x2d;

        cgc_transmit(in_stack_00000004,(int)&bytes_3 + 3,1,local_48);

        i = -i;

      }

      in_stack_ffffff78 = (int *)i;

      cgc_output_number_printf(i,10,auint,min,in_stack_ffffff88);

      in_stack_ffffff80 = (undefined1 *)auint;

    }

    else if (bytes._3_1_ == 's') {

      pcStack_10 = *ppcStack_30;

      bytes._3_1_ = 0x73;

      ppcStack_30 = ppcStack_30 + 1;

      for (n = 0; iVar2 = n, cVar1 = cgc_strlen((char *)in_stack_ffffff78), (uint)iVar2 < cVar1;

          n = n + 1) {

        bytes_2._3_1_ = pcStack_10[n];

        in_stack_ffffff78 = (int *)((int)&bytes_2 + 3);

        in_stack_ffffff80 = local_40;

        cgc_transmit(in_stack_00000004,in_stack_ffffff78,1);

      }

    }

    else if (bytes._3_1_ == 'u') {

      in_stack_ffffff78 = (int *)*ppcStack_30;

      ppcStack_30 = ppcStack_30 + 1;

      ap = (va_list)in_stack_ffffff78;

      cgc_output_number_printf((int)in_stack_ffffff78,10,auint,min,in_stack_ffffff88);

      in_stack_ffffff80 = (undefined1 *)auint;

    }

    else {

      if (bytes._3_1_ == 'x') goto LAB_0001340d;

      in_stack_ffffff78 = (int *)((int)&bytes_5 + 3);

      in_stack_ffffff80 = local_58;

      bytes_5._3_1_ = bytes._3_1_;

      cgc_transmit(in_stack_00000004,in_stack_ffffff78,1);

    }
```
3D_Image_Toolkit: [Transform] Converted IF-ELSE chain/siblings to SWITCH at line 3079

Makes a if else chain into switch case in a file that already has a bunch of switch statements.

After
```c
switch (new_init[0xffe]) {
    case '\0':
        px = cgc_SkewX;


        exec_task = (task_callback)(int)(short)new_init._4092_2_;


        cgc_RunTask((t3DCPixel **)cgc_SkewX,exec_task,iVar3);
        break;
    case '\x01':
        px = cgc_SkewY;


        exec_task = (task_callback)(int)(short)new_init._4092_2_;


        cgc_RunTask((t3DCPixel **)cgc_SkewY,exec_task,iVar3);
        break;
    case '\x02':
        px = cgc_SkewZ;


        exec_task = (task_callback)(int)(short)new_init._4092_2_;


        cgc_RunTask((t3DCPixel **)cgc_SkewZ,exec_task,iVar3);
        break;
    default:
        cgc_printf((char *)px,"Incorrect coordinate provided.\n");
        break;
}
```


Before 
```c
      if (new_init[0xffe] == '\0') {

        px = cgc_SkewX;

        exec_task = (task_callback)(int)(short)new_init._4092_2_;

        cgc_RunTask((t3DCPixel **)cgc_SkewX,exec_task,iVar3);

      }

      else if (new_init[0xffe] == '\x01') {

        px = cgc_SkewY;

        exec_task = (task_callback)(int)(short)new_init._4092_2_;

        cgc_RunTask((t3DCPixel **)cgc_SkewY,exec_task,iVar3);

      }

      else if (new_init[0xffe] == '\x02') {

        px = cgc_SkewZ;

        exec_task = (task_callback)(int)(short)new_init._4092_2_;

        cgc_RunTask((t3DCPixel **)cgc_SkewZ,exec_task,iVar3);

      }

      else {

        cgc_printf((char *)px,"Incorrect coordinate provided.\n");

      }
```