type PermissionDialogProps = {
  action: string;
  onApprove: () => void;
  onDeny: () => void;
};

export function PermissionDialog({ action, onApprove, onDeny }: PermissionDialogProps) {
  return (
    <dialog className="permission-dialog" open>
      <h2>Confirm Action</h2>
      <p>{action}</p>
      <div className="dialog-actions">
        <button type="button" onClick={onDeny}>
          Deny
        </button>
        <button type="button" onClick={onApprove}>
          Allow
        </button>
      </div>
    </dialog>
  );
}
